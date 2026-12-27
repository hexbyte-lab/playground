import pygame

from features.measure import FEATURES, gap_middle, next_tower
from interface.theme import BORDER, CARD, MUTED, RADIUS, SENSES, SOFT, bar, dot_face, rounded_box, write
from sky.towers import HEIGHT, TOWER_WIDTH

SPACE = 16
TALL = 72
DASH = 6


class SensesView:
    def __init__(self, width):
        self.wide = (width - SPACE * (len(FEATURES) - 1)) // len(FEATURES)

    def draw_cards(self, screen, left, top, features):
        for number, (name, value) in enumerate(zip(FEATURES, features)):
            x = left + number * (self.wide + SPACE)
            screen.blit(rounded_box((self.wide, TALL), RADIUS, CARD, BORDER), (x, top))
            write(screen, name, 17, color=MUTED, midleft=(x + 18, top + 25))
            write(screen, f"{value:.2f}", 20, True, midright=(x + self.wide - 18, top + 25))
            self.draw_bar(screen, x + 18, top + 48, self.wide - 36, value, SENSES[name], name == "speed")

    def draw_bar(self, screen, x, y, room, value, color, both_ways):
        bar(screen, SOFT, pygame.Rect(x, y, room, 6))
        start = x + room / 2 if both_ways else x
        end = x + value * room
        if abs(end - start) >= 3:
            bar(screen, color, pygame.Rect(round(min(start, end)), y, round(abs(end - start)), 6))
        if both_ways:
            pygame.draw.rect(screen, MUTED, (round(start) - 1, y - 3, 2, 12))

    def draw_lines(self, view, bird, towers):
        tower = next_tower(bird, towers)
        middle = tower.x + TOWER_WIDTH / 2
        self.dashes(view, SENSES["height"], (bird.x, bird.y + 24), (bird.x, HEIGHT - 8))
        self.dashes(view, SENSES["gap"], (middle, gap_middle(tower) + 10), (middle, HEIGHT - 8))
        self.dashes(view, SENSES["tower"], (bird.x + 30, bird.y), (tower.x + TOWER_WIDTH, bird.y))
        for color, radius in ((SENSES["gap"], 7), ("#ffffff", 3)):
            dot = dot_face(color, radius)
            view.blit(dot, dot.get_rect(center=(middle, gap_middle(tower))))
        self.arrow(view, bird)

    def dashes(self, view, color, start, end):
        along = 0 if end[0] != start[0] else 1
        place, limit = start[along], end[along]
        while place < limit:
            stop = min(place + DASH, limit)
            line = [(place, start[1]), (stop, start[1])] if along == 0 else [(start[0], place), (start[0], stop)]
            pygame.draw.line(view, color, *line, 2)
            place += DASH * 2

    def arrow(self, view, bird):
        reach = max(-56, min(56, bird.fall * 5))
        if abs(reach) < 10:
            return
        x, tip = bird.x - 34, bird.y + reach
        back = tip - (8 if reach > 0 else -8)
        pygame.draw.line(view, SENSES["speed"], (x, bird.y), (x, back), 3)
        head = [(x + 0.5, tip), (x - 5.5, back), (x + 6.5, back)]
        pygame.draw.polygon(view, SENSES["speed"], head)
        pygame.draw.aalines(view, SENSES["speed"], True, head)
