import time

import pygame
import torch

from game.ball import RADIUS
from game.high_score.best import HighScore
from game.paddle import HEIGHT, WIDE, WIDTH
from game.play import LIVES
from game.world import Blockbuster
from interface.cards.aim import AimCard
from interface.cards.dataset import DatasetCard
from interface.cards.exploration import ExplorationCard
from interface.cards.learning import LearningCard
from interface.cards.regression import RegressionCard
from interface.cards.reward import RewardCard
from learning.checkpoint.player import SavedPlayer
from learning.checkpoint.save import Checkpoint
from interface.theme import (
    ACCENT, ARENA, BG, BORDER, CARD, GOOD, HEART, MUTED, ROWS, TEXT,
    block_face, dot, frame_corners, heart, rounded_box, write,
)
from learning.learner import Learner
from learning.regression.study import SPOTS
from learning.reward.points import give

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
LEFT, RIGHT = (pygame.K_LEFT, pygame.K_a), (pygame.K_RIGHT, pygame.K_d)


class App:
    def __init__(self, high_score=None, checkpoint=None):
        pygame.init()
        torch.set_num_threads(1)
        self.screen = pygame.display.set_mode(SIZE)
        pygame.display.set_caption("Blockbuster")
        self.view = pygame.Surface((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.high_score = high_score or HighScore()
        self.checkpoint = checkpoint or Checkpoint()
        self.world, self.saved = Blockbuster(), None
        self.open, self.fast = True, False
        self.mode = "Training"
        self.start_over()

    @property
    def human(self):
        return self.mode == "You play"

    @property
    def play(self):
        return self.world.play if self.human else self.player.play

    @property
    def player(self):
        return self.saved or self.learner

    def start_over(self):
        self.checkpoint.caught = None
        self.saved = self.last = None
        self.learner = Learner(self.checkpoint)
        areas = [
            pygame.Rect(VIEW.right + MARGIN + column * (SIDE + SPACE), MARGIN + row * (CARD_TALL + SPACE), SIDE, CARD_TALL)
            for column in range(2) for row in range(3)
        ]
        self.exploration, self.reward = ExplorationCard(areas[0]), RewardCard(areas[1])
        self.dataset = DatasetCard(areas[2], self.learner.tries)
        self.regression, self.aim = RegressionCard(areas[3]), AimCard(areas[4])
        self.learning = LearningCard(areas[5], self.learner.progress, self.checkpoint)
        self.fresh_start()

    @property
    def cards(self):
        return self.exploration, self.reward, self.dataset, self.regression, self.aim, self.learning

    def fresh_start(self):
        self.rest, self.last_x = REST, self.play.paddle.x
        self.paused = self.record = False
        self.reward.new_game()

    def new_game(self):
        if self.human:
            self.world.reset()
        else:
            self.next_player()
        self.fresh_start()

    def next_player(self):
        if self.saved and self.saved.play.over:
            self.last = self.saved.play.score
        if self.learner.new_record and not self.saved:
            self.learner.new_record = False
            self.saved = SavedPlayer(self.checkpoint)
        else:
            self.saved = None
            self.learner.new_game()

    def switch(self, mode):
        if mode != self.mode:
            self.mode = mode
            self.exploration = ExplorationCard(self.exploration.area)
            self.reward = RewardCard(self.reward.area)
            self.regression.guesses = None
            self.new_game()

    def press(self):
        if self.paused:
            self.paused = False
        elif not self.human:
            self.paused = True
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
            self.paused = not self.paused and (self.play.flying or not self.human)
        elif event.type == pygame.WINDOWFOCUSLOST and self.human:
            self.paused = self.paused or self.play.flying

    def steer(self):
        keys = pygame.key.get_pressed()
        self.play.paddle.slide(any(keys[key] for key in RIGHT) - any(keys[key] for key in LEFT))
        reward = give(self.play.tick())
        if self.high_score.beat(self.play.score):
            self.record = True
        return reward

    def advance(self):
        if self.play.over:
            self.rest -= 1
            if not self.human and (self.fast or self.rest <= 0):
                self.new_game()
            return
        reward = self.steer() if self.human else self.player.step()
        ball, paddle = self.play.ball, self.play.paddle
        slider = (paddle.x - WIDE / 2) / (WIDTH - WIDE)
        move = (paddle.x > self.last_x) - (paddle.x < self.last_x) if self.human else self.player.move
        self.exploration.watch(slider, ball.x / WIDTH, move)
        self.reward.watch(reward)
        self.last_x = paddle.x

    def update(self):
        if self.paused:
            return
        end = time.perf_counter() + FAST
        self.advance()
        while self.fast and not self.human and time.perf_counter() < end:
            self.advance()
        self.show()

    def show(self):
        ball, paddle = self.play.ball, self.play.paddle
        player = self.learner if self.human else self.player
        falling = self.play.flying and ball.down > 0
        self.dataset.watch(paddle.x / WIDTH, ball.x / WIDTH, falling)
        guesses = player.student.guess(self.play) if falling else None
        slider = (paddle.x - WIDE / 2) / (WIDTH - WIDE)
        self.regression.watch(guesses.tolist() if falling else None, slider)
        if falling:
            place = player.aim.place(player.student.landing(guesses), self.play.blocks)
            self.aim.watch(player.aim.pay[place].tolist(), None if self.human else player.part)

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
        ahead = not self.human and self.saved and self.play.score > self.high_score.best
        best = GOOD if self.record else TEXT
        for x, name, value, color in (
            (VIEW.right - 150, "Score", self.play.score, GOOD if ahead else TEXT),
            (VIEW.right, "Your high score", self.high_score.best, best),
        ):
            write(self.screen, name, 16, False, MUTED, topright=(x, middle - 32))
            write(self.screen, f"{value:,}", 28, True, color, topright=(x, middle - 12))

    def draw_status(self):
        for number in range(LIVES):
            face = heart(HEART if number < self.play.lives else BORDER)
            self.view.blit(face, face.get_rect(midleft=(23 + number * 30, 34)))
        write(self.view, f"Level {self.play.level}", 17, True, MUTED, midright=(WIDTH - 23, 32))
        if self.human:
            return
        if self.saved:
            write(self.view, "Checkpoint plays against you", 17, True, TEXT, center=(WIDTH / 2, 32))
        elif self.last is not None:
            color = GOOD if self.last > self.high_score.best else MUTED
            write(self.view, f"Last checkpoint scored {self.last:,}", 17, True, color, center=(WIDTH / 2, 32))

    def draw_game(self):
        self.view.fill(ARENA)
        self.draw_status()
        for block in self.play.blocks:
            self.view.blit(block_face(block.area.size, ROWS[block.row]), block.area)
        area = self.play.paddle.area
        self.view.blit(rounded_box(area.size, 8, ACCENT), area)
        if not self.human:
            self.draw_move(area)
            if self.regression.guesses:
                self.draw_guesses(self.regression.guesses)
        if not self.play.over:
            ball = self.play.ball
            self.view.blit(dot("#ffffff", RADIUS), (ball.x - RADIUS, ball.y - RADIUS))

    def draw_move(self, area):
        for side, x in ((-1, area.left - 16), (1, area.right + 16)):
            color = GOOD if self.player.move == side else BORDER
            tip = (x + 7 * side, area.centery)
            pygame.draw.polygon(self.view, color, [tip, (x - 5 * side, tip[1] - 8), (x - 5 * side, tip[1] + 8)])

    def draw_guesses(self, guesses):
        span = (WIDTH - WIDE) / (SPOTS - 1)
        for number, points in enumerate(guesses):
            color = pygame.Color(BORDER).lerp(GOOD, max(0, min(1, (points + 3) / 4)))
            area = round(WIDE / 2 + number * span) - 3, HEIGHT - 16, 7, 5
            pygame.draw.rect(self.view, color, area, border_radius=2)

    def draw_words(self):
        middle = WIDTH / 2
        if self.play.over and (self.human or not self.fast):
            size = 400, 230
            card = rounded_box(size, 22, BG, BORDER)
            self.view.blit(card, card.get_rect(center=(middle, 370)))
            title, color = ("New high score!", GOOD) if self.record else ("Game over", MUTED)
            if not self.human and self.saved:
                beat = self.play.score > self.high_score.best
                title, color = ("Checkpoint beat you!", GOOD) if beat else ("You are still ahead!", ACCENT)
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
            card.draw(self.screen, pygame.mouse.get_pos())
        pygame.mouse.set_visible(not self.human or not self.play.flying or self.paused)

    def frame(self):
        for event in pygame.event.get():
            self.handle(event)
        self.update()
        self.draw()
        pygame.display.flip()
        self.clock.tick(FPS)

    def run(self):
        while self.open:
            self.frame()
        pygame.quit()
