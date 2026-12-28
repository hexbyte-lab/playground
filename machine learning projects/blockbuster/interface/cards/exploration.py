from collections import deque

from interface.theme import (
    ACCENT, BG, BORDER, CARD, MUTED, Sketch, draw_card, draw_key, rounded_box, write,
)

MOVES = {-1: "Left", 0: "Stay", 1: "Right"}
MOMENTS = 300
PILL = 54, 28
BALL = "#8b97b3"


class ExplorationCard:
    def __init__(self, area):
        self.area = area
        self.path = deque(maxlen=MOMENTS)
        self.move = 0

    def watch(self, slider, ball, move):
        self.path.append((slider, ball))
        self.move = move

    def draw(self, view, pointer):
        area = self.area
        draw_card(view, area, "Exploration")
        for number, (move, name) in enumerate(MOVES.items()):
            spot = area.right - 20 - (3 - number) * 60 + 6, area.y + 13
            chosen = move == self.move
            view.blit(rounded_box(PILL, 14, ACCENT if chosen else BORDER), spot)
            write(view, name, 14, True, BG if chosen else MUTED, center=(spot[0] + 27, spot[1] + 13))
        right = draw_key(view, area.x + 20, area.y + 58, ACCENT, "Slider")
        draw_key(view, right + 16, area.y + 58, BALL, "Ball")
        if len(self.path) < 2:
            return
        wide, tall = area.width - 40, area.height - 94
        sketch = Sketch((wide, tall))
        start = MOMENTS - len(self.path)
        for which, color, width in ((1, BALL, 2), (0, ACCENT, 3)):
            sketch.line([
                (6 + (start + number) * (wide - 12) / MOMENTS, 6 + moment[which] * (tall - 12))
                for number, moment in enumerate(self.path)
            ], color, width)
        sketch.dot((wide - 7, 6 + self.path[-1][0] * (tall - 12)), 5, ACCENT, CARD)
        view.blit(sketch.finish(), (area.x + 20, area.y + 78))
