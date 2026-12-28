import time

import pygame
import torch

from game.ball import RADIUS
from game.paddle import HEIGHT, WIDTH
from game.play import LIVES, Play
from interface.cards.lookahead import LookaheadCard
from interface.cards.physics import PhysicsCard
from interface.cards.reward import RewardCard
from interface.cards.shot import ShotCard
from interface.cards.training import TrainingCard
from interface.cards.values import ValuesCard
from interface.theme import (
    ACCENT, ARENA, BG, BORDER, CARD, GOOD, HEART, MUTED, ROWS, TEXT,
    block_face, dot, frame_corners, heart, rounded_box, write,
)
from learning.player import Player
from learning.training.trainer import Trainer

MARGIN, HEADER = 24, 92
FPS = 60
REST = 45
FAST = 0.009
SIDE, SPACE = 410, 16
VIEW = pygame.Rect(MARGIN, HEADER, WIDTH, HEIGHT)
SIZE = WIDTH + 2 * SIDE + SPACE + 3 * MARGIN, HEADER + HEIGHT + MARGIN
CARD_TALL = (SIZE[1] - 2 * MARGIN - 2 * SPACE) // 3
TABS = {
    "You play": pygame.Rect(MARGIN + 190, 28, 84, 36),
    "Training": pygame.Rect(MARGIN + 274, 28, 84, 36),
}
FAST_BUTTON = pygame.Rect(MARGIN + 370, 28, 62, 36)
NEW_BUTTON = pygame.Rect(MARGIN + 440, 28, 98, 36)
CARDS = PhysicsCard, ShotCard, ValuesCard, LookaheadCard, RewardCard, TrainingCard
LEFT, RIGHT = (pygame.K_LEFT, pygame.K_a), (pygame.K_RIGHT, pygame.K_d)


class App:
    def __init__(self):
        pygame.init()
        torch.set_num_threads(1)
        self.screen = pygame.display.set_mode(SIZE)
        pygame.display.set_caption("Blockbuster")
        self.view = pygame.Surface((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.yours, self.trainer = Play(), None
        self.open, self.fast = True, False
        self.mode = "Training"
        self.start_over()

    @property
    def human(self):
        return self.mode == "You play"

    @property
    def play(self):
        return self.yours if self.human else self.player.play

    def start_over(self):
        if self.trainer:
            self.trainer.stop()
        self.trainer = Trainer()
        self.player, self.best = Player(self.trainer.network), 0
        self.cards = [
            card(pygame.Rect(
                VIEW.right + MARGIN + number // 3 * (SIDE + SPACE), MARGIN + number % 3 * (CARD_TALL + SPACE),
                SIDE, CARD_TALL,
            ))
            for number, card in enumerate(CARDS)
        ]
        self.fresh_start()

    def fresh_start(self):
        self.rest = REST
        self.paused = self.record = False
        self.trainer.running.set()

    def new_game(self):
        if self.human:
            self.yours = Play()
        else:
            self.player.new_game()
        self.fresh_start()

    def pause(self, paused):
        self.paused = paused
        if paused and not self.human:
            self.trainer.running.clear()
        else:
            self.trainer.running.set()

    def switch(self, mode):
        if mode != self.mode:
            self.mode = mode
            self.new_game() if self.human else self.fresh_start()

    def press(self):
        if self.paused:
            self.pause(False)
        elif not self.human:
            self.pause(True)
        elif self.play.over:
            self.new_game()
        else:
            self.play.launch()

    def click(self, spot):
        tab = next((name for name, area in TABS.items() if area.collidepoint(spot)), None)
        if tab:
            self.switch(tab)
        elif not self.human and FAST_BUTTON.collidepoint(spot):
            self.fast = not self.fast
        elif not self.human and NEW_BUTTON.collidepoint(spot):
            self.start_over()
        elif self.human or VIEW.collidepoint(spot):
            self.press()

    def handle(self, event):
        if event.type == pygame.QUIT:
            self.open = False
        elif event.type == pygame.MOUSEMOTION and self.human and not self.paused and not self.play.over:
            self.play.paddle.place(event.pos[0] - VIEW.x)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.click(event.pos)
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            self.press()
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_f and not self.human:
            self.fast = not self.fast
        elif event.type == pygame.KEYDOWN and event.key in (pygame.K_p, pygame.K_ESCAPE):
            self.pause(not self.paused and (self.play.flying or not self.human))
        elif event.type == pygame.WINDOWFOCUSLOST and self.human:
            self.pause(self.paused or self.play.flying)

    def steer(self):
        keys = pygame.key.get_pressed()
        self.play.paddle.slide(any(keys[key] for key in RIGHT) - any(keys[key] for key in LEFT))
        self.play.tick()

    def advance(self):
        if self.play.over:
            self.rest -= 1
            if not self.human and (self.fast or self.rest <= 0):
                self.new_game()
            return
        if self.human:
            self.steer()
            return
        self.player.step()
        if self.play.score > self.best:
            self.best, self.record = self.play.score, True

    def update(self):
        if self.paused:
            return
        end = time.perf_counter() + FAST
        self.advance()
        while self.fast and not self.human and time.perf_counter() < end:
            self.advance()

    def draw_button(self, name, area, chosen):
        color = ACCENT if chosen else CARD
        self.screen.blit(rounded_box(area.size, 18, color, ACCENT if chosen else BORDER), area)
        write(self.screen, name, 16, True, BG if chosen else TEXT, center=(area.centerx, area.centery - 1))

    def draw_header(self):
        middle = HEADER / 2
        write(self.screen, "Blockbuster", 32, True, midleft=(MARGIN, middle))
        self.screen.blit(rounded_box((168, 36), 18, CARD, BORDER), TABS["You play"])
        for name, area in TABS.items():
            chosen = name == self.mode
            if chosen:
                self.screen.blit(rounded_box(area.size, 18, ACCENT), area)
            write(self.screen, name, 16, True, BG if chosen else MUTED, center=(area.centerx, area.centery - 1))
        if not self.human:
            self.draw_button("Fast", FAST_BUTTON, self.fast)
            self.draw_button("Start over", NEW_BUTTON, False)
        numbers = [("Score", self.play.score, TEXT)]
        if not self.human:
            numbers.append(("Model's best", self.best, GOOD if self.record else TEXT))
        for number, (name, value, color) in enumerate(reversed(numbers)):
            x = VIEW.right - 150 * number
            write(self.screen, name, 16, False, MUTED, topright=(x, middle - 32))
            write(self.screen, f"{value:,}", 28, True, color, topright=(x, middle - 12))

    def draw_status(self):
        for number in range(LIVES):
            face = heart(HEART if number < self.play.lives else BORDER)
            self.view.blit(face, face.get_rect(midleft=(23 + number * 30, 34)))
        write(self.view, f"Level {self.play.level}", 17, True, MUTED, midright=(WIDTH - 23, 32))

    def draw_game(self):
        self.view.fill(ARENA)
        self.draw_status()
        for block in self.play.blocks.values():
            self.view.blit(block_face(block.area.size, ROWS[block.row]), block.area)
        if not self.human and self.player.flight:
            self.draw_path()
        area = self.play.paddle.area
        self.view.blit(rounded_box(area.size, 8, ACCENT), area)
        if not self.play.over:
            ball = self.play.ball
            self.view.blit(dot("#ffffff", RADIUS), (ball.x - RADIUS, ball.y - RADIUS))

    def draw_path(self):
        flight = self.player.flight
        for spot in flight.path[self.player.age::4]:
            face = dot(MUTED, 2)
            self.view.blit(face, face.get_rect(center=spot))
        if flight.spot is not None:
            face = dot(GOOD, 5)
            self.view.blit(face, face.get_rect(center=(flight.spot, HEIGHT - 53)))

    def draw_words(self):
        middle = WIDTH / 2
        if self.play.over and (self.human or not self.fast):
            size = 400, 230
            card = rounded_box(size, 22, BG, BORDER)
            self.view.blit(card, card.get_rect(center=(middle, 370)))
            title, color = ("New best!", GOOD) if self.record else ("Game over", MUTED)
            write(self.view, title, 24, True, color, center=(middle, 298))
            write(self.view, f"{self.play.score:,}", 64, True, center=(middle, 362))
            hint = "Click or press Space to play again" if self.human else "Next game starts by itself"
            write(self.view, hint, 18, False, MUTED, center=(middle, 440))
        elif self.paused:
            write(self.view, "Paused", 44, True, center=(middle, 370))
            write(self.view, "Click or press Space to go on", 18, False, MUTED, center=(middle, 416))
        elif self.human and not self.play.flying:
            write(self.view, "Click or press Space to launch", 22, True, center=(middle, 400))
            write(self.view, "Move with the mouse or arrow keys", 18, False, MUTED, center=(middle, 434))

    def draw(self):
        self.screen.fill(BG)
        self.draw_header()
        self.draw_game()
        self.draw_words()
        self.view.blit(frame_corners((WIDTH, HEIGHT), 18), (0, 0))
        self.screen.blit(self.view, VIEW)
        for card in self.cards:
            card.draw(self.screen, self.player, self.trainer)
        pygame.mouse.set_visible(not self.human or not self.play.flying or self.paused)

    def frame(self):
        for event in pygame.event.get():
            self.handle(event)
        self.update()
        self.draw()
        pygame.display.flip()
        self.clock.tick(FPS)

    def run(self):
        try:
            while self.open:
                self.frame()
        finally:
            self.trainer.stop()
            pygame.quit()
