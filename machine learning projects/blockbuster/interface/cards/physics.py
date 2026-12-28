import pygame

from game.paddle import WIDTH
from interface.theme import BORDER, GOOD, MUTED, Sketch, draw_card, write

SHOWN = 60


class PhysicsCard:
    def __init__(self, area):
        self.area = area
        self.plot = pygame.Rect(area.x + 20, area.y + 78, area.width - 40, area.height - 96)

    def draw(self, view, player, trainer):
        area, plot = self.area, self.plot
        draw_card(view, area, "1  Catch by physics")
        landings = player.landings[-SHOWN:]
        off = max((abs(planned - real) for planned, real in landings), default=0)
        if landings:
            write(view, f"off by {off:.1f} px", 19, True, GOOD, midright=(area.right - 20, area.y + 26))
        write(view, "Where it said", 15, False, MUTED, midleft=(plot.x, area.y + 58))
        write(view, "Where it landed", 15, False, MUTED, midleft=(plot.x, plot.bottom - 2))
        top, low = plot.y + 8, plot.bottom - 24
        for y in (top, low):
            pygame.draw.line(view, BORDER, (plot.x, y), (plot.right, y))
        if not landings:
            return
        sketch = Sketch((plot.width, low - top + 16))
        for number, (planned, real) in enumerate(landings[-12:]):
            start = planned / WIDTH * plot.width, 8
            end = real / WIDTH * plot.width, low - top + 8
            shade = pygame.Color(BORDER).lerp(GOOD, (number + 1) / len(landings[-12:]))
            sketch.line([start, end], shade, 1)
            sketch.dot(start, 3, shade)
            sketch.dot(end, 3, shade)
        view.blit(sketch.finish(), (plot.x, top - 8))
