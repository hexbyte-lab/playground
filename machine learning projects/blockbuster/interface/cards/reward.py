from collections import deque

import pygame

from interface.theme import BORDER, GOOD, HEART, MUTED, TEXT, draw_card, draw_key, write

SHOWN = 30
BAR = 8
UNIT = 24
GLOW = 40


class RewardCard:
    def __init__(self, area):
        self.area = area
        self.given = deque(maxlen=SHOWN)
        self.total, self.glow = 0, 0

    def new_game(self):
        self.total = 0

    def watch(self, reward):
        self.glow = max(0, self.glow - 1)
        if reward:
            self.given.append(reward)
            self.total += reward
            self.glow = GLOW

    def draw(self, view, pointer):
        area = self.area
        draw_card(view, area, "Reward")
        right = draw_key(view, area.x + 20, area.y + 58, GOOD, "Bounce +1")
        draw_key(view, right + 16, area.y + 58, HEART, "Miss −3")
        color = pygame.Color(TEXT)
        if self.glow:
            color = color.lerp(GOOD if self.given[-1] > 0 else HEART, self.glow / GLOW)
        total = f"{self.total:+d}".replace("-", "−") if self.total else "0"
        write(view, total, 26, True, tuple(color), midright=(area.right - 20, area.y + 26))
        middle, step = area.y + 110, (area.width - 40) / SHOWN
        pygame.draw.line(view, BORDER, (area.x + 20, middle), (area.right - 21, middle))
        if not self.given:
            write(view, "Waiting for the first try", 15, False, MUTED, center=(area.centerx, middle + 26))
        for number, reward in enumerate(self.given):
            x = round(area.x + 20 + number * step + (step - BAR) / 2)
            if reward > 0:
                bar = pygame.Rect(x, middle - UNIT - 1, BAR, UNIT)
            else:
                bar = pygame.Rect(x, middle + 2, BAR, 3 * UNIT)
            pygame.draw.rect(view, GOOD if reward > 0 else HEART, bar, border_radius=3)
