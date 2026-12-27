import pygame

from interface.theme import BG, GOOD, SOFT, bar, blend, card_face, pill, rounded_box
from ranking.rank import BEST

SIZE = (820, 320)
FLOOR = 268
TALLEST = 150
FADE_AT = 1.2
FADE = 0.5
ENTER = 0.25


class RankingView:
    def __init__(self, flock, art, colors):
        self.flock = flock
        self.colors = colors
        self.card = card_face(SIZE, "Ranking")
        self.copied = pill(f"best {BEST}  →  next {flock}", 18, GOOD, BG).copy()
        self.heads = [pygame.transform.smoothscale(art[color, True], (30, 30)) for color in colors]

    def draw(self, view, order, birds, age):
        enter = min(1, age / ENTER)
        scrim = pygame.Surface(view.get_size())
        scrim.fill(BG)
        scrim.set_alpha(round(120 * enter))
        view.blit(scrim, (0, 0))
        card = self.card.copy()
        farthest = max(1, birds[order[0]].far)
        grow = 1 - (1 - min(1, age / 0.7)) ** 3
        fade = max(0, min(1, (age - FADE_AT) / FADE))
        step = (SIZE[0] - 48) / self.flock
        for place, number in enumerate(order):
            chosen = place < BEST
            tall = max(6, round(TALLEST * birds[number].far / farthest * grow))
            x = 24 + place * step
            color = self.colors[number] if chosen else tuple(blend(self.colors[number], SOFT, round(fade * 10) / 10))
            card.blit(rounded_box((round(step - 5), tall), 3, color), (x + 2, FLOOR - tall))
            head = self.heads[number]
            head.set_alpha(255 if chosen else round(255 - 200 * fade))
            card.blit(head, head.get_rect(center=(x + step / 2, FLOOR - tall - 17)))
        if fade:
            bar(card, GOOD, pygame.Rect(26, FLOOR + 10, round((step * BEST - 4) * fade), 4))
            self.copied.set_alpha(round(255 * fade))
            card.blit(self.copied, self.copied.get_rect(midright=(SIZE[0] - 20, 30)))
        card.set_alpha(round(255 * enter))
        spot = card.get_rect(center=(view.get_width() / 2, view.get_height() / 2 + 34 + 16 * (1 - enter)))
        view.blit(card, spot)
