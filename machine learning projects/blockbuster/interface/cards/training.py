import pygame

from interface.theme import ACCENT, BORDER, CARD, GOOD, MUTED, TEXT, Sketch, draw_card, thin_out, write

SMOOTH, MOST = 6, 150
TOP = 100


def smooth(values):
    return [sum(part) / len(part) for part in (
        values[max(0, end - SMOOTH):end] for end in range(1, len(values) + 1)
    )]


class TrainingCard:
    def __init__(self, area):
        self.area, self.scores = area, []

    def draw(self, view, player, trainer):
        area = self.area
        self.scores += trainer.new_scores()
        draw_card(view, area, "6  Training")
        write(view, f"{trainer.shots.value:,} shots", 19, True, TEXT, midright=(area.right - 20, area.y + 26))
        left, half = area.x + 20, area.centerx + 40
        write(view, "Shots to clear a wall", 15, False, MUTED, midleft=(left, area.y + 58))
        write(view, "Walls cleared", 15, False, MUTED, midleft=(half, area.y + 58))
        plot = pygame.Rect(left, area.y + 106, area.width - 40, area.height - 124)
        pygame.draw.line(view, BORDER, plot.bottomleft, plot.bottomright)
        if not self.scores:
            write(view, "Playing its first games", 15, False, MUTED, center=plot.center)
            return
        shots = smooth([score[1] for score in self.scores])
        cleared = smooth([score[2] for score in self.scores[-SMOOTH:]])[-1]
        write(view, f"{shots[-1]:.0f}", 26, True, GOOD, midleft=(left, area.y + 84))
        write(view, f"{cleared:.0f}%", 26, True, ACCENT, midleft=(half, area.y + 84))
        values = thin_out(shots, MOST)
        room = plot.width - 12, plot.height - 12
        curve = [
            (6 + number * room[0] / max(1, len(values) - 1), 6 + (1 - value / TOP) * room[1])
            for number, value in enumerate(values)
        ]
        sketch = Sketch(plot.size)
        sketch.line(curve, GOOD, 2)
        sketch.dot(curve[-1], 4, GOOD, CARD)
        view.blit(sketch.finish(), plot)
