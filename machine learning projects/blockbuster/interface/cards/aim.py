import pygame

from interface.theme import ACCENT, BORDER, GOOD, MUTED, draw_card, rounded_box, write
from learning.policy.aim import PARTS

SPACE = 5
TALLEST = 84


class AimCard:
    def __init__(self, area):
        self.area = area
        self.pay, self.part = [0] * PARTS, None

    def watch(self, pay, part):
        self.pay, self.part = pay, part

    def draw(self, view, pointer):
        area = self.area
        draw_card(view, area, "Aim")
        write(view, "Blocks each part breaks", 15, False, MUTED, midright=(area.right - 20, area.y + 26))
        step = (area.width - 40 + SPACE) / PARTS
        wide, floor = round(step - SPACE), area.bottom - 54
        top = max(1, *self.pay)
        best = max(self.pay)
        for number, pay in enumerate(self.pay):
            x = round(area.x + 20 + number * step)
            chosen = number == self.part
            tall = max(4, round(TALLEST * max(0, pay) / top))
            color = GOOD if best > 0 and pay == best else BORDER
            pygame.draw.rect(view, color, (x, floor - 8 - tall, wide, tall), border_radius=5)
            write(view, f"{max(0, pay):.1f}", 14, False, MUTED, midbottom=(x + wide / 2, floor - 12 - tall))
            view.blit(rounded_box((wide, 14), 5, ACCENT if chosen else BORDER), (x, floor))
        write(view, "Left edge", 14, False, MUTED, topleft=(area.x + 20, floor + 19))
        write(view, "Right edge", 14, False, MUTED, topright=(area.right - 20, floor + 19))
