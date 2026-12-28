from functools import lru_cache

import pygame

BG = "#0b0f1a"
ARENA = "#10172a"
CARD = "#131a2a"
BORDER = "#26314a"
TEXT = "#f3f6fc"
MUTED = "#9aa8c4"
ACCENT = "#7c9cff"
GOOD = "#3ddc97"
HEART = "#ff6b6b"
ROWS = ("#ff6b7d", "#ff9a5c", "#ffd35c", "#4ddb9c", "#4fc3ff", "#9a8cff")

SHARP = 4
FONT = "C:/Windows/Fonts/segoeui.ttf"
BOLD = "C:/Windows/Fonts/seguisb.ttf"


@lru_cache(maxsize=None)
def font(size, bold=False):
    return pygame.font.Font(BOLD if bold else FONT, size)


@lru_cache(maxsize=512)
def words(text, size, bold=False, color=TEXT):
    return font(size, bold).render(text, True, color)


def write(view, text, size, bold=False, color=TEXT, **place):
    face = words(text, size, bold, color)
    return view.blit(face, face.get_rect(**place))


@lru_cache(maxsize=256)
def rounded_box(size, radius, fill, edge=None):
    big = pygame.Surface((size[0] * SHARP, size[1] * SHARP), pygame.SRCALPHA)
    pygame.draw.rect(big, edge or fill, big.get_rect(), border_radius=radius * SHARP)
    if edge:
        inner = big.get_rect().inflate(-2 * SHARP, -2 * SHARP)
        pygame.draw.rect(big, fill, inner, border_radius=(radius - 1) * SHARP)
    return pygame.transform.smoothscale(big, size)


@lru_cache(maxsize=64)
def block_face(size, color):
    face = rounded_box(size, 7, color).copy()
    shine = rounded_box((size[0] - 12, 3), 1, "#ffffff").copy()
    shine.set_alpha(90)
    face.blit(shine, (6, 4))
    return face


@lru_cache(maxsize=64)
def dot(color, radius):
    big = pygame.Surface((radius * 8, radius * 8), pygame.SRCALPHA)
    pygame.draw.circle(big, color, (radius * 4, radius * 4), radius * 4)
    return pygame.transform.smoothscale(big, (radius * 2, radius * 2))


@lru_cache(maxsize=4)
def heart(color, size=24):
    big = pygame.Surface((240, 240), pygame.SRCALPHA)
    pygame.draw.circle(big, color, (72, 82), 54)
    pygame.draw.circle(big, color, (168, 82), 54)
    pygame.draw.polygon(big, color, [(26, 110), (120, 220), (214, 110), (120, 60)])
    return pygame.transform.smoothscale(big, (size, size))


@lru_cache(maxsize=4)
def frame_corners(size, radius):
    big = pygame.Surface((size[0] * 2, size[1] * 2), pygame.SRCALPHA)
    big.fill(BG)
    pygame.draw.rect(big, BORDER, big.get_rect(), border_radius=radius * 2)
    pygame.draw.rect(big, (0, 0, 0, 0), big.get_rect().inflate(-4, -4), border_radius=radius * 2 - 2)
    return pygame.transform.smoothscale(big, size)


class Sketch:
    def __init__(self, size):
        self.size = size
        self.big = pygame.Surface((size[0] * 3, size[1] * 3), pygame.SRCALPHA)

    def line(self, points, color, width=2):
        points = [(x * 3, y * 3) for x, y in points]
        for start, end in zip(points, points[1:]):
            pygame.draw.line(self.big, color, start, end, width * 3)
        for point in points:
            pygame.draw.circle(self.big, color, point, width * 1.5)

    def fill(self, points, color):
        pygame.draw.polygon(self.big, color, [(x * 3, y * 3) for x, y in points])

    def dot(self, spot, radius, color, ring=None):
        spot = spot[0] * 3, spot[1] * 3
        if ring:
            pygame.draw.circle(self.big, ring, spot, (radius + 2) * 3)
        pygame.draw.circle(self.big, color, spot, radius * 3)

    def finish(self):
        return pygame.transform.smoothscale(self.big, self.size)


def thin_out(values, most):
    if len(values) <= most:
        return list(values)
    return [values[round(number * (len(values) - 1) / (most - 1))] for number in range(most)]


def draw_card(view, area, title):
    view.blit(rounded_box(area.size, 18, CARD, BORDER), area)
    write(view, title, 19, True, midleft=(area.x + 20, area.y + 26))


def draw_key(view, x, y, color, text):
    view.blit(dot(color, 5), (x, y - 5))
    return write(view, text, 15, False, MUTED, midleft=(x + 17, y - 1)).right
