import pygame

from game.paddle import WIDE, WIDTH
from interface.theme import ARENA, BORDER, CARD, GOOD, MUTED, TEXT, dot, draw_card, draw_key, rounded_box, write

PLOT = 226, 150
MISSED = "#5d6d92"


class DatasetCard:
    def __init__(self, area, tries):
        self.area, self.tries = area, tries
        self.plot = pygame.Rect((area.x + 20, area.y + 50), PLOT)
        self.face = rounded_box(PLOT, 10, ARENA, BORDER).copy()
        self.drawn, self.now = 0, None

    def spot(self, stood, ball):
        slider = (stood * WIDTH - WIDE / 2) / (WIDTH - WIDE)
        return 8 + slider * (PLOT[0] - 16), 8 + (1 - ball) * (PLOT[1] - 16)

    def watch(self, stood, ball, falling):
        self.now = (stood, ball) if falling else None

    def draw_new(self):
        for stood, ball, bounced in self.tries.spots[self.drawn:]:
            face = dot(GOOD if bounced else MISSED, 2)
            self.face.blit(face, face.get_rect(center=self.spot(stood, ball)))
        self.drawn = len(self.tries.spots)

    def draw(self, view, pointer):
        area, tries = self.area, self.tries
        self.draw_new()
        draw_card(view, area, "Dataset")
        write(view, f"{tries.count:,} {'try' if tries.count == 1 else 'tries'}", 19, True, midright=(area.right - 20, area.y + 26))
        view.blit(self.face, self.plot)
        if self.now:
            x, y = self.spot(*self.now)
            for color, radius in ((CARD, 8), (TEXT, 6)):
                face = dot(color, radius)
                view.blit(face, face.get_rect(center=(self.plot.x + x, self.plot.y + y)))
        x, y = self.plot.right + 18, self.plot.y + 14
        draw_key(view, x, y, GOOD, f"{tries.bounced:,} bounced")
        draw_key(view, x, y + 28, MISSED, f"{tries.count - tries.bounced:,} missed")
        draw_key(view, x, y + 56, TEXT, "Right now")
        write(view, "Across: slider", 14, False, MUTED, topleft=(x, y + 98))
        write(view, "Up: ball", 14, False, MUTED, topleft=(x, y + 116))
