import math
import random

import numpy as np
import pygame

from interface.theme import SHARP, smooth
from sky.towers import HEIGHT, TOWER_WIDTH, WIDTH

SKY = ("#0e1533", "#25366b", "#5a639c")
FAR = ("#33427a", 0.12, 175, 34)
NEAR = ("#1f2b55", 0.3, 95, 26)
GROUND = "#141d3c"
STONE = ("#a3b1d6", "#7584b0", "#4d5a86")
SHADE = "#3b4670"
LIGHT = "#ffd98a"
MOON = (650, 140)
GLOW = 120


def draw_sky():
    face = pygame.Surface((WIDTH, HEIGHT))
    top, middle, bottom = (pygame.Color(color) for color in SKY)
    for y in range(HEIGHT):
        part = y / HEIGHT * 2
        color = top.lerp(middle, part) if part < 1 else middle.lerp(bottom, part - 1)
        pygame.draw.line(face, color, (0, y), (WIDTH, y))
    glow = pygame.Surface((GLOW * 2, GLOW * 2), pygame.SRCALPHA)
    glow.fill((255, 236, 200, 0))
    across, down = np.ogrid[-GLOW:GLOW, -GLOW:GLOW]
    near = np.clip(1 - np.sqrt(across ** 2 + down ** 2) / GLOW, 0, 1)
    pygame.surfarray.pixels_alpha(glow)[:] = (110 * near ** 2).astype(np.uint8)
    face.blit(glow, glow.get_rect(center=MOON))
    stars = pygame.Surface((WIDTH * SHARP, HEIGHT * SHARP), pygame.SRCALPHA)
    stars.fill((255, 241, 207, 0))
    dice = random.Random(7)
    for _ in range(90):
        x, y = dice.random() * WIDTH, dice.random() ** 1.6 * HEIGHT * 0.6
        ink = (255, 255, 255, round(dice.uniform(60, 200)))
        pygame.draw.circle(stars, ink, (x * SHARP, y * SHARP), dice.uniform(1.6, 3.8))
    x, y = MOON[0] * SHARP, MOON[1] * SHARP
    pygame.draw.circle(stars, "#f6e8c8", (x, y), 28 * SHARP)
    for a, b, size in ((-10, -6, 7), (9, 5, 5), (-3, 12, 3), (10, -12, 3)):
        pygame.draw.circle(stars, "#e3d1a8", (x + a * SHARP, y + b * SHARP), size * SHARP)
    face.blit(smooth(stars, (WIDTH, HEIGHT)), (0, 0))
    return face


def draw_hills(color, tall, wave):
    big = pygame.Surface((WIDTH * 2, (tall + wave * 2) * 2), pygame.SRCALPHA)
    clear = pygame.Color(color)
    clear.a = 0
    big.fill(clear)
    points = [(0, big.get_height())]
    for x in range(0, WIDTH * 2 + 1, 4):
        turn = 2 * math.pi * x / (WIDTH * 2)
        rise = math.sin(turn * 2) + 0.5 * math.sin(turn * 5 + 1) + 0.25 * math.sin(turn * 11 + 2)
        points.append((x, (wave - rise * wave / 1.75) * 2))
    points.append((WIDTH * 2, big.get_height()))
    pygame.draw.polygon(big, color, points)
    return smooth(big, (WIDTH, tall + wave * 2))


def shaded(size, radius):
    face = pygame.Surface(size, pygame.SRCALPHA)
    light, middle, dark = (pygame.Color(color) for color in STONE)
    for x in range(size[0]):
        part = x / size[0] * 2
        color = light.lerp(middle, part) if part < 1 else middle.lerp(dark, part - 1)
        pygame.draw.line(face, color, (x, 0), (x, size[1]))
    mask = pygame.Surface(size, pygame.SRCALPHA)
    pygame.draw.rect(mask, "white", mask.get_rect(), border_radius=radius)
    face.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    return face


def draw_tower():
    unit = SHARP
    big = pygame.Surface((TOWER_WIDTH * unit, HEIGHT * unit), pygame.SRCALPHA)

    def block(color, x, y, width, height, radius=0):
        part = pygame.Surface((round(width * unit), round(height * unit)), pygame.SRCALPHA)
        pygame.draw.rect(part, color, part.get_rect(), border_radius=radius * unit)
        big.blit(part, (x * unit, y * unit))

    big.blit(shaded(((TOWER_WIDTH - 14) * unit, HEIGHT * unit), 0), (7 * unit, 30 * unit))
    for row, y in enumerate(range(52, HEIGHT, 28)):
        for x in ((14, 50) if row % 2 else (11, 53)):
            block((59, 70, 112, 70), x, y, 11, 3, 1)
    block((20, 28, 60, 90), 7, 34, TOWER_WIDTH - 14, 6)
    crown = pygame.Surface((TOWER_WIDTH * unit, 34 * unit), pygame.SRCALPHA)
    for number in range(3):
        pygame.draw.rect(crown, "white", (number * 28 * unit, 0, 20 * unit, 24 * unit), border_radius=3 * unit)
    pygame.draw.rect(crown, "white", (0, 13 * unit, TOWER_WIDTH * unit, 21 * unit), border_radius=4 * unit)
    crown.blit(shaded(crown.get_size(), 0), (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    big.blit(crown, (0, 0))
    block((255, 255, 255, 60), 3, 13, TOWER_WIDTH - 6, 2, 1)
    for y in range(72, HEIGHT, 112):
        block((255, 217, 138, 36), 23, y - 6, 30, 42, 14)
        block(SHADE, 29, y, 18, 30, 9)
        block(LIGHT, 31, y + 3, 14, 25, 7)
        block(SHADE, 37, y + 3, 2, 25)
    return smooth(big, (TOWER_WIDTH, HEIGHT))


class Scenery:
    def __init__(self):
        self.sky = draw_sky()
        self.hills = [(draw_hills(color, tall, wave), pace) for color, pace, tall, wave in (FAR, NEAR)]
        self.tower = draw_tower()
        self.tower_above = pygame.transform.flip(self.tower, False, True)
        self.scroll = 0

    def draw(self, view, towers):
        view.blit(self.sky, (0, 0))
        for face, pace in self.hills:
            x = -(self.scroll * pace % WIDTH)
            y = HEIGHT - face.get_height()
            view.blit(face, (x, y))
            view.blit(face, (x + WIDTH, y))
        for tower in towers:
            view.blit(self.tower_above, (tower.x, tower.top - HEIGHT))
            view.blit(self.tower, (tower.x, tower.bottom))
        pygame.draw.rect(view, GROUND, (0, HEIGHT - 7, WIDTH, 7))
