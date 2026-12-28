import pygame

from interface.theme import BORDER, GOOD, MUTED, draw_card, write

SHOWN = 30


class RewardCard:
    def __init__(self, area):
        self.area = area

    def draw(self, view, player, trainer):
        area = self.area
        draw_card(view, area, "5  Only blocks pay")
        write(view, "Blocks per shot", 15, False, MUTED, midright=(area.right - 20, area.y + 26))
        floor, top = area.bottom - 24, area.y + 72
        pygame.draw.line(view, BORDER, (area.x + 20, floor), (area.right - 21, floor))
        shown = player.rewards[-SHOWN:]
        most, step = max([4, *shown]), (area.width - 40) / SHOWN
        for number, paid in enumerate(shown):
            tall = round((floor - top) * paid / most)
            x = round(area.x + 20 + number * step) + 2
            if paid:
                pygame.draw.rect(view, GOOD, (x, floor - tall, 8, tall), border_radius=3)
                write(view, str(paid), 14, False, MUTED, midbottom=(x + 4, floor - tall))
