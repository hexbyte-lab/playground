import math

from interface.theme import ACCENT, BORDER, GOOD, MUTED, Sketch, draw_card, rounded_box, write
from learning.shots.choice import DIRECTIONS

LONG = 118


class ShotCard:
    def __init__(self, area):
        self.area = area

    def draw(self, view, player, trainer):
        area = self.area
        draw_card(view, area, "2  One choice per bounce")
        write(view, "20 angles", 15, False, MUTED, midright=(area.right - 20, area.y + 26))
        size = area.width - 40, area.height - 74
        sketch, start = Sketch(size), (size[0] / 2, size[1] - 4)
        for number, way in enumerate(DIRECTIONS):
            if number != player.angle:
                sketch.line([start, (start[0] + LONG * math.sin(way), start[1] - LONG * math.cos(way))], BORDER, 2)
        if player.angle is not None:
            way = DIRECTIONS[player.angle]
            tip = start[0] + LONG * math.sin(way), start[1] - LONG * math.cos(way)
            sketch.line([start, tip], GOOD, 4)
            sketch.dot(tip, 6, GOOD)
        view.blit(sketch.finish(), (area.x + 20, area.y + 46))
        paddle = rounded_box((124, 14), 7, ACCENT)
        view.blit(paddle, paddle.get_rect(midtop=(area.centerx, area.bottom - 26)))
