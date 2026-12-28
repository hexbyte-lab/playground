import pygame

from game.paddle import WIDTH
from game.wall import BLOCKS
from interface.theme import ACCENT, BORDER, GOOD, MUTED, ROWS, dot, draw_card, write

CELL = 13, 9
WALL = 150


class ValuesCard:
    def __init__(self, area):
        self.area = area

    def draw(self, view, player, trainer):
        area = self.area
        draw_card(view, area, "3  One network, one job")
        left, top, floor = area.x + 20, area.y + 78, area.bottom - 24
        write(view, "It sees", 15, False, MUTED, midleft=(left, area.y + 58))
        write(view, "It guesses blocks per angle", 15, False, MUTED, midleft=(left + WALL + 26, area.y + 58))
        blocks = player.flight.blocks if player.flight else {}
        for number, block in enumerate(BLOCKS):
            color = ROWS[block.row] if number in blocks else BORDER
            pygame.draw.rect(view, color, (left + block.column * 15, top + block.row * 11, *CELL), border_radius=2)
        pygame.draw.line(view, BORDER, (left, floor), (left + WALL - 2, floor))
        if player.values is None:
            return
        if player.flight.spot is not None:
            face = dot("#ffffff", 5)
            view.blit(face, face.get_rect(center=(left + player.flight.spot / WIDTH * (WALL - 2), floor)))
        start, room = left + WALL + 26, area.right - 20 - left - WALL - 26
        low, high = min(player.values), max(player.values)
        step = room / len(player.values)
        for number, value in enumerate(player.values):
            tall = 8 + round((floor - top - 8) * (value - low) / max(0.01, high - low))
            color = GOOD if number == player.angle else ACCENT
            bar = round(start + number * step), floor - tall, round(step) - 3, tall
            pygame.draw.rect(view, color, bar, border_radius=3)
