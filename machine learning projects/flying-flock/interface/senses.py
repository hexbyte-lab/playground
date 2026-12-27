import pygame

from features.measure import FEATURES, gap_middle, next_tower
from interface.theme import BOLD, BORDER, CARD, FONT, SENSES, SOFT, TEXT, rounded_box
from sky.towers import HEIGHT, TOWER_WIDTH

SPACE = 16
TALL = 72
DASH = 8


class SensesView:
    def __init__(self, width):
        self.wide = (width - SPACE * (len(FEATURES) - 1)) // len(FEATURES)
        self.card = rounded_box((self.wide, TALL), 16, CARD, BORDER)
        self.font = pygame.font.Font(FONT, 19)
        self.bold = pygame.font.Font(BOLD, 21)

    def draw_cards(self, screen, left, top, features):
        for number, (name, value) in enumerate(zip(FEATURES, features)):
            x = left + number * (self.wide + SPACE)
            color = SENSES[name]
            screen.blit(self.card, (x, top))
            pygame.draw.circle(screen, color, (x + 22, top + 25), 5)
            label = self.font.render(name, True, TEXT)
            screen.blit(label, label.get_rect(midleft=(x + 36, top + 24)))
            text = self.bold.render(f"{value:.2f}", True, TEXT)
            screen.blit(text, text.get_rect(midright=(x + self.wide - 18, top + 24)))
            self.draw_bar(screen, x + 18, top + 48, self.wide - 36, value, color, name == "speed")

    def draw_bar(self, screen, x, y, room, value, color, both_ways):
        pygame.draw.rect(screen, SOFT, (x, y, room, 8), border_radius=4)
        start = x + room / 2 if both_ways else x
        end = x + value * room
        area = pygame.Rect(round(min(start, end)), y, max(2, round(abs(end - start))), 8)
        pygame.draw.rect(screen, color, area, border_radius=4)

    def draw_lines(self, view, bird, towers):
        tower = next_tower(bird, towers)
        middle = tower.x + TOWER_WIDTH / 2
        self.dashes(view, SENSES["height"], (bird.x, bird.y + 24), (bird.x, HEIGHT))
        self.dashes(view, SENSES["gap"], (middle, gap_middle(tower)), (middle, HEIGHT))
        self.dashes(view, SENSES["tower"], (bird.x + 28, bird.y), (tower.x + TOWER_WIDTH, bird.y))
        pygame.draw.circle(view, SENSES["gap"], (middle, gap_middle(tower)), 7)
        self.arrow(view, bird)

    def dashes(self, view, color, start, end):
        along = 0 if end[0] != start[0] else 1
        place, limit = start[along], end[along]
        while place < limit:
            stop = min(place + DASH, limit)
            line = [(place, start[1]), (stop, start[1])] if along == 0 else [(start[0], place), (start[0], stop)]
            pygame.draw.line(view, color, *line, 3)
            place += DASH * 2

    def arrow(self, view, bird):
        reach = max(-60, min(60, bird.fall * 5))
        if abs(reach) < 8:
            return
        x, tip = bird.x - 34, bird.y + reach
        back = tip - (8 if reach > 0 else -8)
        pygame.draw.line(view, SENSES["speed"], (x, bird.y), (x, back), 4)
        pygame.draw.polygon(view, SENSES["speed"], [(x, tip), (x - 7, back), (x + 8, back)])
