import math
import time

import pygame

from baseline.best import Baseline
from features.normalize import make_features
from flock.flight import Flight
from interface.senses import SPACE, TALL, SensesView
from interface.theme import (
    BG, BOLD, FEATHERS, GOOD, TEXT,
    button_face, draw_bird, draw_sky, round_corners, shadowed, tower_face,
)
from sky.towers import HEIGHT, WIDTH

FPS = 60
MARGIN = 32
HEADER = 80
TILT = 5
PAUSE = 0.5
PRESS = (pygame.K_SPACE, pygame.K_UP)
WINDOW = (WIDTH + 2 * MARGIN, HEADER + HEIGHT + SPACE + TALL + 24)


class App:
    def __init__(self, baseline=None):
        pygame.init()
        pygame.display.set_caption("Flying Flock")
        self.art = {wing_up: draw_bird(FEATHERS, wing_up) for wing_up in (True, False)}
        pygame.display.set_icon(self.art[True])
        self.screen = pygame.display.set_mode(WINDOW)
        self.clock = pygame.time.Clock()
        self.title = pygame.font.Font(BOLD, 36).render("Flying Flock", True, TEXT)
        self.huge = pygame.font.Font(BOLD, 84)
        self.large = pygame.font.Font(BOLD, 28)
        self.sky = draw_sky()
        self.view = pygame.Surface((WIDTH, HEIGHT))
        self.corners = round_corners((WIDTH, HEIGHT), 20)
        self.tower = tower_face()
        self.tower_above = pygame.transform.flip(self.tower, False, True)
        self.new_best = button_face("New best!", GOOD, BG)
        self.senses = SensesView(WIDTH)
        self.baseline = baseline or Baseline()
        self.open = True
        self.get_ready()

    def get_ready(self):
        self.flight = Flight(1)
        self.playing = False
        self.flap = False
        self.ended = None
        self.record = False

    @property
    def bird(self):
        return self.flight.birds[0]

    def press(self):
        if self.ended:
            if time.monotonic() - self.ended > PAUSE:
                self.get_ready()
            return
        self.playing = True
        self.flap = True

    def handle(self, event):
        if event.type == pygame.QUIT:
            self.open = False
        elif event.type == pygame.KEYDOWN and event.key in PRESS:
            self.press()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.press()

    def update(self):
        if self.ended:
            self.bird.drop()
        elif self.playing:
            self.flight.tick([self.flap])
            self.flap = False
            if self.flight.over():
                self.ended = time.monotonic()
                self.record = self.baseline.beat(self.bird.passed)

    def draw_flight(self):
        self.view.blit(self.sky, (0, 0))
        for tower in self.flight.towers.line:
            self.view.blit(self.tower_above, (tower.x, tower.top - HEIGHT))
            self.view.blit(self.tower, (tower.x, tower.bottom))
        self.senses.draw_lines(self.view, self.bird, self.flight.towers.line)
        now = time.monotonic()
        waiting = not self.playing
        float_up = 8 * math.sin(now * 4) if waiting else 0
        wing_up = now % 0.4 < 0.2 if waiting else self.bird.since_flap < 9
        angle = round(max(-60, min(25, -self.bird.fall * 4)) / TILT) * TILT
        face = pygame.transform.rotozoom(self.art[wing_up], angle, 0.5)
        self.view.blit(face, face.get_rect(center=(self.bird.x, self.bird.y + float_up)))

    def draw_words(self):
        middle = WIDTH / 2
        if self.playing:
            score = shadowed(self.huge, str(self.bird.passed))
            self.view.blit(score, score.get_rect(center=(middle, 80)))
        if self.record:
            self.view.blit(self.new_best, self.new_best.get_rect(center=(middle, 160)))
        if not self.playing or self.ended:
            hint = shadowed(self.large, "Space to try again" if self.ended else "Space to flap")
            self.view.blit(hint, hint.get_rect(center=(middle, HEIGHT * 0.7)))

    def draw(self):
        self.screen.fill(BG)
        self.screen.blit(self.title, self.title.get_rect(midleft=(MARGIN, HEADER / 2)))
        best = self.large.render(f"Best  {self.baseline.best}", True, TEXT)
        self.screen.blit(best, best.get_rect(midright=(WINDOW[0] - MARGIN, HEADER / 2)))
        self.draw_flight()
        self.draw_words()
        self.view.blit(self.corners, (0, 0))
        self.screen.blit(self.view, (MARGIN, HEADER))
        features = make_features(self.flight.birds, self.flight.towers.line)[0]
        self.senses.draw_cards(self.screen, MARGIN, HEADER + HEIGHT + SPACE, features)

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
