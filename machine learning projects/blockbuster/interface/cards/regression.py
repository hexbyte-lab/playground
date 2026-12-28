import pygame

from interface.theme import ACCENT, BORDER, CARD, GOOD, MUTED, TEXT, Sketch, draw_card, draw_key, write

LOW, HIGH = -3.4, 1.4


def signed(points):
    return f"{round(points, 1) + 0.0:+.1f}".replace("-", "−")


class RegressionCard:
    def __init__(self, area):
        self.area = area
        self.plot = pygame.Rect(area.x + 48, area.y + 80, area.width - 68, area.height - 98)
        self.guesses, self.slider = None, 0.5

    def watch(self, guesses, slider):
        self.guesses, self.slider = guesses or self.guesses, slider

    def height(self, points):
        return (HIGH - max(LOW, min(HIGH, points))) / (HIGH - LOW) * self.plot.height

    def draw(self, view, pointer):
        area, plot = self.area, self.plot
        draw_card(view, area, "Regression")
        right = draw_key(view, area.x + 20, area.y + 58, GOOD, "Best spot")
        draw_key(view, right + 16, area.y + 58, ACCENT, "Slider")
        for points, name in ((1, "+1"), (-3, "−3")):
            y = plot.y + self.height(points)
            pygame.draw.line(view, BORDER, (plot.x, y), (plot.right, y))
            write(view, name, 14, False, MUTED, midright=(plot.x - 10, y - 1))
        if not self.guesses:
            return
        last = len(self.guesses) - 1
        curve = [(number / last * plot.width, self.height(points)) for number, points in enumerate(self.guesses)]
        sketch = Sketch(plot.size)
        sketch.fill([(0, plot.height), *curve, (plot.width, plot.height)], (61, 220, 151, 34))
        sketch.line(curve, GOOD, 2)
        best = self.guesses.index(max(self.guesses))
        here = round(self.slider * last)
        sketch.dot(curve[here], 5, ACCENT, CARD)
        sketch.dot(curve[best], 5, GOOD, CARD)
        view.blit(sketch.finish(), plot)
        write(view, signed(self.guesses[best]), 26, True, GOOD, midright=(area.right - 20, area.y + 26))
        if plot.collidepoint(pointer):
            number = round((pointer[0] - plot.x) / plot.width * last)
            x = plot.x + curve[number][0]
            pygame.draw.line(view, MUTED, (x, plot.y), (x, plot.bottom))
            side = {"midleft": (x + 10, plot.centery)} if number < last / 2 else {"midright": (x - 10, plot.centery)}
            write(view, signed(self.guesses[number]), 19, True, TEXT, **side)
