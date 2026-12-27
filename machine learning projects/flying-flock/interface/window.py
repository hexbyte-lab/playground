import math
import time

import pygame

from baseline.best import Baseline
from features.normalize import make_features
from flock.flight import Flight
from flock.flock import FLOCK, Flock
from interface.network import NetworkView
from interface.senses import SPACE, TALL, SensesView
from interface.theme import (
    ACCENT, ACCENT_HOVER, BG, BOLD, BORDER, CARD, FEATHERS, GOOD, SOFT, TEXT,
    button_face, draw_bird, draw_sky, flock_colors, round_corners, shadowed, tower_face,
)
from sky.towers import HEIGHT, WIDTH

FPS = 60
MARGIN = 32
HEADER = 80
PANEL = 340
GAP = 20
TILT = 5
PAUSE = 0.5
NEXT_ROUND = 1.2
FAINT = 110
PRESS = (pygame.K_SPACE, pygame.K_UP)
SKY = pygame.Rect(MARGIN, HEADER, WIDTH, HEIGHT)
WINDOW = (WIDTH + GAP + PANEL + 2 * MARGIN, HEADER + HEIGHT + SPACE + TALL + 24)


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
        self.title = pygame.font.Font(BOLD, 36).render("Flying Flock", True, TEXT)
        self.huge = pygame.font.Font(BOLD, 84)
        self.large = pygame.font.Font(BOLD, 28)
        self.medium = pygame.font.Font(BOLD, 21)
        self.sky = draw_sky()
        self.view = pygame.Surface((WIDTH, HEIGHT))
        self.corners = round_corners((WIDTH, HEIGHT), 20)
        self.tower = tower_face()
        self.tower_above = pygame.transform.flip(self.tower, False, True)
        self.new_best = button_face("New best!", GOOD, BG)
        solid = ((ACCENT, BG), (ACCENT_HOVER, BG))
        soft = ((CARD, TEXT, BORDER), (SOFT, TEXT, BORDER))
        self.faces = {
            name: [button_face(name, *style) for style in styles]
            for name, styles in (("Start", solid), ("Pause", solid), ("You play", soft), ("Flock", soft))
        }
        self.turned = {}
        self.senses = SensesView(WIDTH)
        self.network = NetworkView((PANEL, HEIGHT + SPACE + TALL))
        self.baseline = baseline or Baseline()
        self.open = True
        self.hovering = False
        self.show_flock()

    def show_flock(self):
        self.human = False
        self.running = False
        self.round = 0
        self.next_flock()

    def next_flock(self):
        self.round += 1
        self.flock = Flock()
        self.flight = self.flock.flight
        self.followed = 0
        self.ended = None
        self.record = False

    def get_ready(self):
        self.human = True
        self.running = False
        self.flight = Flight(1)
        self.followed = 0
        self.flap = False
        self.ended = None
        self.record = False

    def buttons(self):
        right = WINDOW[0] - MARGIN
        shown = [("Flock", self.show_flock)] if self.human else [
            ("Pause" if self.running else "Start", self.toggle), ("You play", self.get_ready),
        ]
        for name, action in shown:
            area = self.faces[name][0].get_rect(midright=(right, HEADER / 2))
            yield name, area, action
            right -= self.faces["Pause"][0].get_width() + 12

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
        if self.ended:
            for bird in self.flight.birds:
                bird.drop()
            if not self.human and time.monotonic() - self.ended > NEXT_ROUND:
                self.next_flock()
            return
        if self.human:
            self.flight.tick([self.flap])
            self.flap = False
        else:
            self.flock.tick()
        if self.flight.over():
            self.ended = time.monotonic()
            self.record = self.human and self.baseline.beat(self.flight.best())
        elif not self.bird.alive:
            self.followed = next(number for number, bird in enumerate(self.flight.birds) if bird.alive)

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
        self.view.blit(self.sky, (0, 0))
        for tower in self.flight.towers.line:
            self.view.blit(self.tower_above, (tower.x, tower.top - HEIGHT))
            self.view.blit(self.tower, (tower.x, tower.bottom))
        if self.bird.alive:
            self.senses.draw_lines(self.view, self.bird, self.flight.towers.line)
        self.draw_birds()

    def draw_words(self):
        middle = WIDTH / 2
        if self.running:
            score = shadowed(self.huge, str(self.flight.best()))
            self.view.blit(score, score.get_rect(center=(middle, 80)))
        if self.record:
            self.view.blit(self.new_best, self.new_best.get_rect(center=(middle, 160)))
        if self.human:
            if not self.running or self.ended:
                hint = shadowed(self.large, "Space to try again" if self.ended else "Space to flap")
                self.view.blit(hint, hint.get_rect(center=(middle, HEIGHT * 0.7)))
            return
        flying = shadowed(self.medium, f"flying  {self.flight.flying()} / {FLOCK}")
        self.view.blit(flying, (22, 16))
        count = shadowed(self.medium, f"round  {self.round}")
        self.view.blit(count, count.get_rect(topright=(WIDTH - 22, 16)))

    def draw_header(self):
        self.screen.blit(self.title, self.title.get_rect(midleft=(MARGIN, HEADER / 2)))
        best = self.medium.render(f"Your best  {self.baseline.best}", True, TEXT)
        self.screen.blit(best, best.get_rect(midright=(MARGIN + WIDTH, HEADER / 2)))
        pointer = pygame.mouse.get_pos()
        hovering = False
        for name, area, _ in self.buttons():
            hover = area.collidepoint(pointer)
            hovering = hovering or hover
            self.screen.blit(self.faces[name][hover], area)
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
        self.senses.draw_cards(self.screen, MARGIN, HEADER + HEIGHT + SPACE, features)
        brain = None if self.human else self.flock.brains[self.followed]
        self.network.draw(self.screen, MARGIN + WIDTH + GAP, HEADER, features, brain, self.bird)
        face = self.bird_face(self.color(self.followed), True, 0, False)
        self.screen.blit(face, face.get_rect(center=(WINDOW[0] - MARGIN - 40, HEADER + 32)))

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
