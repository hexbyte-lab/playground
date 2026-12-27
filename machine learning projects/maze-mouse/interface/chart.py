import pygame

from interface.theme import ACCENT, BORDER, CHEESE_COLOR, FONT, GOOD, MUTED, TEXT, WALL, smooth

TOP = 100
BOTTOM = -300
LINES = (100, 0, -100, -200, -300)
LEFT = 48
DOWN = 30
COLORS = {"cheese": CHEESE_COLOR, "wall": WALL, "found": GOOD}


class CurveChart:
    def __init__(self, size):
        self.size = size
        self.font = pygame.font.Font(FONT, 15)
        self.drawn = None

    def height(self, points):
        points = max(BOTTOM, min(TOP, points))
        return 10 + (TOP - points) / (TOP - BOTTOM) * (self.size[1] - DOWN - 20)

    def draw(self, history):
        state = (id(history), len(history.points), len(history.changes))
        if state != self.drawn:
            self.drawn = state
            self.face = self.render(history)
        return self.face

    def render(self, history):
        width, height = self.size
        big = pygame.Surface((width * 2, height * 2), pygame.SRCALPHA)
        right = width - 12
        total = max(1, len(history.curve) - 1)

        def across(turn):
            return LEFT + min(1, turn / total) * (right - LEFT)

        for points in LINES:
            y = self.height(points) * 2
            pygame.draw.line(big, BORDER, (LEFT * 2, y), (right * 2, y), 2)
        for turn, kind in history.changes:
            x = across(turn) * 2
            pygame.draw.line(big, COLORS[kind], (x, 20), (x, self.height(BOTTOM) * 2), 3)
        if history.curve:
            room = right - LEFT
            turns = sorted({round(place * total / room) for place in range(room + 1)})
            line = [
                (across(turn) * 2, self.height(history.curve[turn]) * 2)
                for turn in turns if turn < len(history.curve)
            ]
            for start, end in zip(line, line[1:]):
                pygame.draw.line(big, ACCENT, start, end, 5)
            for point in line:
                pygame.draw.circle(big, ACCENT, point, 2.5)
            pygame.draw.circle(big, TEXT, line[-1], 8)
        face = smooth(big, self.size)
        for points in LINES:
            label = self.font.render(f"{points:+d}" if points else "0", True, MUTED)
            face.blit(label, label.get_rect(midright=(LEFT - 10, self.height(points))))
        label = self.font.render("rounds", True, MUTED)
        face.blit(label, label.get_rect(midright=(right, height - 12)))
        return face
