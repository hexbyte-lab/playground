import pygame

from interface.theme import (
    ACCENT, BORDER, CARD, FEATHERS, GOOD, MUTED, TEXT, card_face, dot_face, smooth, words, write,
)

SIDE = 22
TOP = 56
BOTTOM = 38
SPARE = 1.25
HIGHEST = 3
TWICE = 2


class BenchmarkView:
    def __init__(self, size):
        self.size = size
        self.card = card_face(size, "Benchmark")
        self.big = pygame.Surface((size[0] * TWICE, size[1] * TWICE), pygame.SRCALPHA)
        self.plot = pygame.Rect(SIDE, TOP, size[0] - 2 * SIDE, size[1] - TOP - BOTTOM)

    def spot(self, number, towers, count, top):
        across = (number - 1) / max(1, count - 1)
        up = min(1, towers / top)
        return self.plot.left + across * self.plot.width, self.plot.bottom - up * self.plot.height

    def draw(self, screen, left, top, curve, best, pointer):
        view = self.card.copy()
        points = curve.points()
        count = len(points)
        limit = max(5, best * HIGHEST)
        scale = min(limit, max(5, best * SPARE, max(points) * SPARE))
        spots = [self.spot(number, towers, count, scale) for number, towers in enumerate(points, 1)]
        goal = self.spot(1, best, count, scale)[1]
        self.draw_lines(view, spots, goal)
        self.dot(view, ACCENT, spots[-1])
        beaten = curve.beaten_in(best)
        if beaten:
            self.dot(view, GOOD, spots[beaten - 1])
        label = words(f"you  {best}", 15, True, FEATHERS)
        view.blit(label, label.get_rect(bottomleft=(self.plot.left, goal - 2)))
        caption = f"beaten in round {beaten}" if beaten else f"round {count}"
        write(view, caption, 15, color=TEXT if beaten else MUTED, midright=(self.size[0] - SIDE, self.size[1] - 19))
        shown = self.pointed(view, spots, points, pointer[0] - left, pointer[1] - top)
        write(view, shown or f"flock  {points[-1]}", 17, True, midright=(self.size[0] - SIDE, 28))
        screen.blit(view, (left, top))

    def draw_lines(self, view, spots, goal):
        self.big.fill((0, 0, 0, 0))
        large = [(x * TWICE, y * TWICE) for x, y in spots]
        floor = self.plot.bottom * TWICE
        pygame.draw.line(self.big, BORDER, (self.plot.left * TWICE, floor), (self.plot.right * TWICE, floor), 2)
        if len(large) > 1:
            shade = pygame.Color(ACCENT)
            shade.a = 38
            pygame.draw.polygon(self.big, shade, [(large[0][0], floor), *large, (large[-1][0], floor)])
            pygame.draw.lines(self.big, ACCENT, False, large, 4)
            for spot in large:
                pygame.draw.circle(self.big, ACCENT, spot, 2)
        for x in range(self.plot.left, self.plot.right, 10):
            end = min(x + 5, self.plot.right)
            pygame.draw.line(self.big, FEATHERS, (x * TWICE, goal * TWICE), (end * TWICE, goal * TWICE), 3)
        view.blit(smooth(self.big, self.size), (0, 0))

    def dot(self, view, color, spot):
        for ink, radius in ((CARD, 7), (color, 5)):
            face = dot_face(ink, radius)
            view.blit(face, face.get_rect(center=spot))

    def pointed(self, view, spots, points, x, y):
        if not self.plot.inflate(20, 20).collidepoint(x, y):
            return None
        number = min(range(len(spots)), key=lambda place: abs(spots[place][0] - x))
        pygame.draw.line(view, MUTED, (spots[number][0], self.plot.top), (spots[number][0], self.plot.bottom))
        self.dot(view, ACCENT, spots[number])
        return f"round {number + 1}:  {points[number]}"
