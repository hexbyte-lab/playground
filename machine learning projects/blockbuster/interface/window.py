import pygame

from exploration.explore import Explorer
from game.ball import RADIUS
from game.paddle import HEIGHT, WIDTH
from game.play import LIVES, Play
from high_score.best import HighScore
from interface.theme import (
    ACCENT, ARENA, BG, BORDER, CARD, GOOD, HEART, MUTED, ROWS, TEXT,
    block_face, dot, frame_corners, heart, rounded_box, write,
)

MARGIN, HEADER = 24, 92
FPS = 60
REST = 90
VIEW = pygame.Rect(MARGIN, HEADER, WIDTH, HEIGHT)
TABS = {
    "You play": pygame.Rect(MARGIN + 322, 28, 92, 36),
    "Random": pygame.Rect(MARGIN + 414, 28, 92, 36),
}
LEFT, RIGHT = (pygame.K_LEFT, pygame.K_a), (pygame.K_RIGHT, pygame.K_d)


class App:
    def __init__(self, high_score=None):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH + 2 * MARGIN, HEADER + HEIGHT + MARGIN))
        pygame.display.set_caption("Blockbuster")
        self.view = pygame.Surface((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.high_score = high_score or HighScore()
        self.open = True
        self.human = False
        self.new_game()

    def new_game(self):
        self.play = Play()
        self.explorer = Explorer()
        self.rest = REST
        self.paused = self.record = False

    def switch(self, human):
        if human != self.human:
            self.human = human
            self.new_game()

    def press(self):
        if self.paused:
            self.paused = False
        elif self.play.over:
            self.new_game()
        elif self.human:
            self.play.launch()

    def handle(self, event):
        if event.type == pygame.QUIT:
            self.open = False
        elif event.type == pygame.MOUSEMOTION and self.human and not self.paused and not self.play.over:
            self.play.paddle.place(event.pos[0] - VIEW.x)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            tab = next((name for name, area in TABS.items() if area.collidepoint(event.pos)), None)
            if tab:
                self.switch(tab == "You play")
            else:
                self.press()
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            self.press()
        elif event.type == pygame.KEYDOWN and event.key in (pygame.K_p, pygame.K_ESCAPE):
            self.paused = not self.paused and self.play.flying
        elif event.type == pygame.WINDOWFOCUSLOST and self.human:
            self.paused = self.paused or self.play.flying

    def steer(self):
        if self.human:
            keys = pygame.key.get_pressed()
            return any(keys[key] for key in RIGHT) - any(keys[key] for key in LEFT)
        self.play.launch()
        return self.explorer.choose()

    def update(self):
        if self.paused:
            return
        if self.play.over:
            self.rest -= 1
            if not self.human and self.rest <= 0:
                self.new_game()
            return
        direction = self.steer()
        if direction:
            self.play.paddle.slide(direction)
        self.play.tick()
        if self.human and self.high_score.beat(self.play.score):
            self.record = True

    def draw_header(self):
        middle = HEADER / 2
        write(self.screen, "Blockbuster", 32, True, midleft=(MARGIN, middle))
        for number in range(LIVES):
            face = heart(HEART if number < self.play.lives else BORDER)
            self.screen.blit(face, face.get_rect(midleft=(MARGIN + 210 + number * 30, middle + 2)))
        self.screen.blit(rounded_box((184, 36), 18, CARD, BORDER), TABS["You play"])
        for name, area in TABS.items():
            chosen = self.human == (name == "You play")
            if chosen:
                self.screen.blit(rounded_box(area.size, 18, ACCENT), area)
            write(self.screen, name, 16, True, BG if chosen else MUTED, center=(area.centerx, area.centery - 1))
        best = GOOD if self.record else TEXT
        for x, name, value, color in (
            (VIEW.right - 290, "Level", self.play.level, TEXT),
            (VIEW.right - 150, "Score", self.play.score, TEXT),
            (VIEW.right, "High score", self.high_score.best, best),
        ):
            write(self.screen, name, 16, False, MUTED, topright=(x, middle - 32))
            write(self.screen, f"{value:,}", 28, True, color, topright=(x, middle - 12))

    def draw_game(self):
        self.view.fill(ARENA)
        for block in self.play.blocks:
            self.view.blit(block_face(block.area.size, ROWS[block.row]), block.area)
        area = self.play.paddle.area
        self.view.blit(rounded_box(area.size, 8, ACCENT), area)
        if not self.human:
            self.draw_move(area)
        if not self.play.over:
            ball = self.play.ball
            self.view.blit(dot("#ffffff", RADIUS), (ball.x - RADIUS, ball.y - RADIUS))

    def draw_move(self, area):
        for side, x in ((-1, area.left - 16), (1, area.right + 16)):
            color = GOOD if self.explorer.move == side else BORDER
            tip = (x + 7 * side, area.centery)
            pygame.draw.polygon(self.view, color, [tip, (x - 5 * side, tip[1] - 8), (x - 5 * side, tip[1] + 8)])

    def draw_words(self):
        middle = WIDTH / 2
        if self.play.over:
            size = 400, 230
            card = rounded_box(size, 22, BG, BORDER)
            self.view.blit(card, card.get_rect(center=(middle, 370)))
            title, color = ("New high score!", GOOD) if self.record else ("Game over", MUTED)
            write(self.view, title, 24, True, color, center=(middle, 298))
            write(self.view, f"{self.play.score:,}", 64, True, center=(middle, 362))
            write(self.view, "Click or press Space to play again" if self.human else "Next game starts by itself", 18, False, MUTED, center=(middle, 440))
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
