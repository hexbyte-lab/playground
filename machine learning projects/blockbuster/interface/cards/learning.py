import pygame

from interface.theme import ACCENT, BORDER, CARD, GOOD, MUTED, TEXT, Sketch, dot, draw_card, thin_out, write

MOST = 120
SMOOTH = 10


def smooth(values):
    return [sum(part) / len(part) for part in (
        values[max(0, end - SMOOTH):end] for end in range(1, len(values) + 1)
    )]


class LearningCard:
    def __init__(self, area, progress, checkpoint):
        self.area, self.progress, self.checkpoint = area, progress, checkpoint

    def draw_curve(self, view, plot, name, values, top, color, unit, record=None):
        write(view, name, 15, False, MUTED, topleft=(plot.x, self.area.y + 48))
        now = f"{values[-1]:.0f}{unit}" if values else "–"
        write(view, now, 26, True, color if values else MUTED, topleft=(plot.x, self.area.y + 66))
        pygame.draw.line(view, BORDER, plot.bottomleft, plot.bottomright)
        if not values:
            return
        saved = (record / max(1, len(values) - 1), values[record]) if record is not None else None
        values = thin_out(values, MOST)
        room = plot.width - 12, plot.height - 12
        curve = [
            (6 + number * room[0] / max(1, len(values) - 1), 6 + (1 - value / top) * room[1])
            for number, value in enumerate(values)
        ]
        sketch = Sketch(plot.size)
        sketch.line(curve, color, 2)
        sketch.dot(curve[-1], 4, color, CARD)
        if saved:
            sketch.dot((6 + saved[0] * room[0], 6 + (1 - saved[1] / top) * room[1]), 5, TEXT, CARD)
        view.blit(sketch.finish(), plot)

    def draw(self, view, pointer):
        area, progress = self.area, self.progress
        draw_card(view, area, "Learning curve")
        if self.checkpoint.caught is not None:
            spot = area.right - 20, area.y + 26
            used = f", used {len(progress.returns)}×" if progress.returns else ""
            edge = write(view, f"Checkpoint {self.checkpoint.caught:.0f}%{used}", 15, True, TEXT, midright=spot).left
            view.blit(dot(TEXT, 5), (edge - 17, area.y + 22))
        wide = (area.width - 64) // 2
        left = pygame.Rect(area.x + 20, area.y + 104, wide, area.height - 122)
        walls = smooth(progress.walls)
        self.draw_curve(view, left, "Balls caught", progress.caught, 100, GOOD, "%", progress.record)
        for spot in progress.returns:
            x = left.x + 6 + spot * (left.width - 12) / max(1, len(progress.caught) - 1)
            pygame.draw.line(view, TEXT, (x, left.bottom - 7), (x, left.bottom - 1), 2)
        self.draw_curve(view, left.move(wide + 24, 0), "Bounces per wall", walls, max([1, *walls]), ACCENT, "")
