import math
import time

import pygame

from baseline.best import Baseline
from benchmark.curve import LearningCurve
from features.normalize import make_features
from flock.flight import Flight
from flock.flock import FLOCK, Flock
from interface.benchmark import BenchmarkView
from interface.controls import Controls
from interface.feathers import Feathers
from interface.network import NetworkView
from interface.ranking import RankingView
from interface.scenery import Scenery
from interface.senses import SPACE, TALL, SensesView
from interface.theme import (
    BG, FEATHERS, GOOD, RADIUS, TEXT, draw_bird, flock_colors, key_hint, pill, round_corners, write,
)
from sky.towers import HEIGHT, SPEED, WIDTH

FPS = 60
MARGIN = 32
HEADER = 84
PANEL = 340
BRAIN = 470
TILT = 5
PAUSE = 0.5
NEXT_ROUND = 3
FAST_TICKS = 10
FAINT = 90
CHEER = 3
POP = 0.18
PRESS = (pygame.K_SPACE, pygame.K_UP)
SKY = pygame.Rect(MARGIN, HEADER, WIDTH, HEIGHT)
SIDE = SKY.right + SPACE
WINDOW = (SIDE + PANEL + MARGIN, HEADER + HEIGHT + SPACE + TALL + MARGIN)


class App:
    def __init__(self, baseline=None):
        pygame.init()
        pygame.display.set_caption("Flying Flock")
        self.colors = flock_colors(FLOCK)
        self.art = {
            (color, wing_up): draw_bird(color, wing_up)
            for color in [FEATHERS, *self.colors] for wing_up in (True, False)
        }
        pygame.display.set_icon(self.art[FEATHERS, True])
        self.screen = pygame.display.set_mode(WINDOW)
        self.clock = pygame.time.Clock()
        self.view = pygame.Surface((WIDTH, HEIGHT))
        self.corners = round_corners((WIDTH, HEIGHT), RADIUS)
        self.turned = {}
        self.scenery = Scenery()
        self.feathers = Feathers()
        self.controls = Controls()
        self.senses = SensesView(WIDTH)
        self.network = NetworkView((PANEL, BRAIN))
        self.benchmark = BenchmarkView((PANEL, HEIGHT + TALL - BRAIN))
        self.ranking = RankingView(FLOCK, self.art, self.colors)
        self.baseline = baseline or Baseline()
        self.open = True
        self.hovering = False
        self.fast = False
        self.new_flock()

    def new_flock(self):
        self.running = False
        self.round = 1
        self.curve = LearningCurve()
        self.cheered = None
        self.show(Flock())

    def next_round(self):
        self.round += 1
        self.curve.finish_round()
        self.show(self.flock.next_flock())

    def show_flock(self):
        if not self.human:
            return
        self.running = False
        if self.flock.flight.over():
            self.next_round()
        else:
            self.show(self.flock)

    def show(self, flock):
        self.human = False
        self.flock = flock
        self.start(flock.flight)
        self.follow()

    def start(self, flight):
        self.flight = flight
        self.ended = None
        self.record = False
        self.popped = 0
        self.feathers.clear()

    def follow(self):
        self.followed = next(number for number, bird in enumerate(self.flight.birds) if bird.alive)

    def change_speed(self):
        self.fast = not self.fast
        if self.fast:
            self.running = True

    def you_play(self):
        if not self.human:
            self.get_ready()

    def get_ready(self):
        self.human = True
        self.running = False
        self.flap = False
        self.followed = 0
        self.start(Flight(1))

    def buttons(self):
        _, tabs = self.controls.tab_areas(SKY.right, HEADER / 2)
        yield "Flock", tabs["Flock"], self.show_flock
        yield "You play", tabs["You play"], self.you_play
        if self.human:
            return
        right = WINDOW[0] - MARGIN
        for name, action in (
            ("Pause" if self.running else "Start", self.toggle),
            ("Slow" if self.fast else "Fast", self.change_speed),
            ("New flock", self.new_flock),
        ):
            area = self.controls.faces[name][0].get_rect(midright=(right, HEADER / 2))
            yield name, area, action
            right = area.left - 10

    @property
    def bird(self):
        return self.flight.birds[self.followed]

    def color(self, number):
        return FEATHERS if self.human else self.colors[number]

    def toggle(self):
        self.running = not self.running

    def press(self):
        if not self.human:
            self.toggle()
        elif not self.ended:
            self.running = True
            self.flap = True
        elif time.monotonic() - self.ended > PAUSE:
            self.get_ready()

    def handle(self, event):
        if event.type == pygame.QUIT:
            self.open = False
        elif event.type == pygame.KEYDOWN and event.key in PRESS:
            self.press()
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_f and not self.human:
            self.change_speed()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for _, area, action in list(self.buttons()):
                if area.collidepoint(event.pos):
                    action()
                    return
            if SKY.collidepoint(event.pos):
                self.press()

    def update(self):
        if not self.running:
            return
        for _ in range(FAST_TICKS if self.fast and not self.human else 1):
            self.tick()

    def tick(self):
        if self.ended:
            for bird in self.flight.birds:
                bird.drop()
            if not self.human and (self.fast or time.monotonic() - self.ended > NEXT_ROUND):
                self.next_round()
            return
        alive = [number for number, bird in enumerate(self.flight.birds) if bird.alive]
        before = self.flight.best()
        if self.human:
            self.flight.tick([self.flap])
            self.flap = False
        else:
            self.flock.tick()
            self.curve.update(self.flight.best())
            if not self.cheered and self.flight.best() > self.baseline.best:
                self.cheered = time.monotonic()
        self.scenery.scroll += SPEED
        self.react(alive, before)
        if self.flight.over():
            self.ended = time.monotonic()
            self.record = self.human and self.baseline.beat(self.flight.best())
            if self.record:
                self.cheered = None
            self.order = self.flock.ranking()
        elif not self.bird.alive:
            self.follow()

    def react(self, alive, before):
        if self.fast and not self.human:
            return
        if self.flight.best() > before:
            self.popped = time.monotonic()
        for number in alive:
            bird = self.flight.birds[number]
            if not bird.alive:
                self.feathers.burst(bird.x, bird.y, self.color(number))

    def bird_face(self, color, wing_up, angle, faint):
        key = color, wing_up, angle, faint
        if key not in self.turned:
            face = pygame.transform.rotozoom(self.art[color, wing_up], angle, 0.5)
            face.set_alpha(FAINT if faint else 255)
            self.turned[key] = face
        return self.turned[key]

    def draw_birds(self):
        now = time.monotonic()
        waiting = self.human and not self.running
        float_up = 8 * math.sin(now * 4) if waiting else 0
        order = sorted(range(len(self.flight.birds)), key=lambda number: (
            number == self.followed, self.flight.birds[number].alive,
        ))
        for number in order:
            bird = self.flight.birds[number]
            wing_up = now % 0.4 < 0.2 if waiting else bird.since_flap < 9
            angle = round(max(-60, min(25, -bird.fall * 4)) / TILT) * TILT
            face = self.bird_face(self.color(number), wing_up, angle, not self.human and not bird.alive)
            self.view.blit(face, face.get_rect(center=(bird.x, bird.y + float_up)))

    def draw_flight(self):
        self.scenery.draw(self.view, self.flight.towers.line)
        if self.bird.alive:
            self.senses.draw_lines(self.view, self.bird, self.flight.towers.line)
        self.draw_birds()
        self.feathers.draw(self.view)

    def draw_words(self):
        now, middle = time.monotonic(), WIDTH / 2
        if not self.human and self.ended:
            self.ranking.draw(self.view, self.order, self.flight.birds, now - self.ended)
        if self.human:
            self.place(pill(f"best  {self.baseline.best}"), topright=(WIDTH - 16, 16))
        else:
            self.place(pill(f"flying  {self.flight.flying()} / {FLOCK}"), topleft=(16, 16))
            self.place(pill(f"round  {self.round}"), topright=(WIDTH - 16, 16))
        if self.running:
            score = pill(str(self.flight.best()), 58, tall=78)
            swell = max(0, 1 - (now - self.popped) / POP)
            if swell:
                score = pygame.transform.rotozoom(score, 0, 1 + 0.16 * swell)
            self.place(score, center=(middle, 58))
        cheering = not self.human and self.cheered and now - self.cheered < CHEER
        if self.record or cheering:
            text = "New best!" if self.record else "The flock beat you!"
            self.place(pill(text, 20, GOOD, BG, 42), center=(middle, 126))
        if not self.running or (self.human and self.ended):
            ending = "to try again" if self.ended and self.human else "to flap" if self.human else "to fly"
            if self.human or not self.ended:
                self.place(key_hint("Press", "Space", ending), center=(middle, HEIGHT * 0.72))

    def place(self, face, **spot):
        self.view.blit(face, face.get_rect(**spot))

    def draw_header(self):
        logo = self.bird_face(FEATHERS, True, 0, False)
        self.screen.blit(logo, logo.get_rect(midleft=(MARGIN - 3, HEADER / 2 - 1)))
        write(self.screen, "Flying Flock", 32, True, TEXT, midleft=(MARGIN + 56, HEADER / 2 - 2))
        pointer = pygame.mouse.get_pos()
        box, tabs = self.controls.tab_areas(SKY.right, HEADER / 2)
        self.controls.draw_tabs(self.screen, box, tabs, "You play" if self.human else "Flock", pointer)
        hovering = False
        for name, area, _ in self.buttons():
            hover = area.collidepoint(pointer)
            hovering = hovering or hover
            if name not in tabs:
                self.controls.draw_button(self.screen, name, area, hover)
        if hovering != self.hovering:
            self.hovering = hovering
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND if hovering else pygame.SYSTEM_CURSOR_ARROW)

    def draw(self):
        self.screen.fill(BG)
        self.draw_header()
        self.draw_flight()
        self.draw_words()
        self.view.blit(self.corners, (0, 0))
        self.screen.blit(self.view, SKY)
        features = make_features([self.bird], self.flight.towers.line)[0].tolist()
        self.senses.draw_cards(self.screen, MARGIN, SKY.bottom + SPACE, features)
        brain = None if self.human else self.flock.brains[self.followed]
        face = self.bird_face(self.color(self.followed), True, 0, False)
        self.network.draw(self.screen, SIDE, HEADER, features, brain, self.bird, face)
        self.benchmark.draw(
            self.screen, SIDE, HEADER + BRAIN + SPACE,
            self.curve, self.baseline.best, pygame.mouse.get_pos(),
        )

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
