import pygame

from interface.theme import BG, BOLD, BORDER, CARD, GOOD, SOFT, TEXT, button_face, rounded_box
from ranking.rank import BEST

SIZE = (820, 330)
FLOOR = 268
TALLEST = 150
FADE_AT = 1.2
FADE = 0.5


class RankingView:
    def __init__(self, flock, art, colors):
        self.flock = flock
        self.colors = colors
        self.card = rounded_box(SIZE, 20, CARD, BORDER)
        self.card.blit(pygame.font.Font(BOLD, 20).render("Ranking", True, TEXT), (24, 16))
        self.copied = button_face(f"best {BEST}  →  next {flock}", GOOD, BG)
        self.heads = [pygame.transform.smoothscale(art[color, True], (28, 28)) for color in colors]

    def draw(self, view, order, birds, age):
        card = self.card.copy()
        farthest = max(1, birds[order[0]].far)
        grow = min(1, age / 0.6)
        fade = max(0, min(1, (age - FADE_AT) / FADE))
        step = (SIZE[0] - 48) / self.flock
        for place, number in enumerate(order):
            chosen = place < BEST
            tall = max(3, TALLEST * birds[number].far / farthest * grow)
            x = 24 + place * step
            color = pygame.Color(self.colors[number])
            if not chosen:
                color = color.lerp(SOFT, fade)
            pygame.draw.rect(card, color, (x + 2, FLOOR - tall, step - 4, tall), border_radius=3)
            head = self.heads[number]
            head.set_alpha(255 if chosen else round(255 - 200 * fade))
            card.blit(head, head.get_rect(center=(x + step / 2, FLOOR - tall - 15)))
        if fade:
            pygame.draw.rect(card, GOOD, (26, FLOOR + 8, step * BEST - 4, 4), border_radius=2)
            self.copied.set_alpha(round(255 * fade))
            card.blit(self.copied, self.copied.get_rect(midright=(SIZE[0] - 20, 32)))
        view.blit(card, card.get_rect(center=(view.get_width() / 2, view.get_height() / 2 + 40)))
