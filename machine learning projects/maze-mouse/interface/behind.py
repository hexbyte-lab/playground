import time

import pygame

from interface.theme import BAD, BEST, FONT, GOOD, MUTED, RANDOM, TEXT
from learning.scores import LEARNING_RATE, LOOK_AHEAD

ROW = 31
REFRESH = 0.25
SPEED_WINDOW = 0.5
CHOICES = {"best": BEST, "random": RANDOM, "you": TEXT}


class BehindScenes:
    def __init__(self, width):
        self.width = width
        self.font = pygame.font.Font(FONT, 17)
        self.forget()

    def forget(self):
        self.moves = 0
        self.counted = (0, time.monotonic())
        self.speed = 0
        self.latest = None
        self.shown = None
        self.refreshed = 0

    def record(self, choice, push):
        self.moves += 1
        self.latest = (choice, push)

    def tick(self, fast):
        now = time.monotonic()
        count, since = self.counted
        if now - since >= SPEED_WINDOW:
            self.speed = (self.moves - count) / (now - since)
            self.counted = (self.moves, now)
        if not fast or now - self.refreshed >= REFRESH:
            self.shown = self.latest
            self.refreshed = now

    def rows(self, explore, route, shortest):
        odds = f"{explore:.0%} random" if explore else "never random"
        if self.shown:
            choice, push = self.shown
            yield "Choice", [(odds + "   ", MUTED), (choice, CHOICES[choice])]
            yield "Result", [
                (f"{push['points']:+d}", GOOD if push["points"] > 0 else BAD),
                (f"  and {LOOK_AHEAD:.0%} of {push['future']:.1f} ahead", TEXT),
            ]
            yield "Surprise", [(f"{push['surprise']:+.1f}", GOOD if push["surprise"] > 0 else BAD)]
            yield "Score", [
                (f"{LEARNING_RATE:.0%} push   ", MUTED), (f"{push['before']:.1f} → {push['after']:.1f}", TEXT),
            ]
        else:
            yield "Choice", [(odds, MUTED)]
            yield "Result", [("–", MUTED)]
            yield "Surprise", [("–", MUTED)]
            yield "Score", [(f"{LEARNING_RATE:.0%} push", MUTED)]
        yield "Speed", [(f"{self.speed:,.0f} moves a second", TEXT)]
        mouse = f"{route} steps" if route else "lost"
        best = f"{shortest}" if shortest else "none"
        yield "Route", [(mouse, TEXT), (f"   shortest {best}", MUTED)]

    def draw(self, screen, left, top, explore, route, shortest):
        for place, (name, parts) in enumerate(self.rows(explore, route, shortest)):
            middle = top + place * ROW
            label = self.font.render(name, True, MUTED)
            screen.blit(label, label.get_rect(midleft=(left, middle)))
            right = left + self.width
            for text, color in reversed(parts):
                value = self.font.render(text, True, color)
                screen.blit(value, value.get_rect(midright=(right, middle)))
                right -= value.get_width()
