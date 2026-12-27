import math
from itertools import product

from PIL import Image, ImageColor, ImageDraw, ImageFont

from features.columns import FEATURES
from interface.theme import ART, AXES, CARD, FONTS, GROUP_COLORS, draw_big_dot

SCALE = 2
REACH = 78
DOT = 4.2
POP = 0.35
BIG_DOT = 14
DROP_HEIGHT = 260
LINK_COLORS = [
    tuple(round(a * 0.6 + b * 0.4) for a, b in zip(ImageColor.getrgb(color), ImageColor.getrgb(CARD)))
    for color in GROUP_COLORS
]
CORNERS = list(product((0, 255), repeat=3))
EDGES = [
    (start, end)
    for start in CORNERS
    for end in CORNERS
    if start < end and sum(a != b for a, b in zip(start, end)) == 1
]


class ColorCube:
    def __init__(self):
        self.turn = -0.6
        self.tilt = 0.42
        self.font = ImageFont.truetype(FONTS + "seguisb.ttf", 13 * SCALE)

    def rotate(self, across, down):
        self.turn += across
        self.tilt = max(-1.4, min(1.4, self.tilt + down))

    def project(self, point):
        red, green, blue = (value / 127.5 - 1 for value in point)
        side = red * math.cos(self.turn) - green * math.sin(self.turn)
        away = red * math.sin(self.turn) + green * math.cos(self.turn)
        up = blue * math.cos(self.tilt) + away * math.sin(self.tilt)
        depth = away * math.cos(self.tilt) - blue * math.sin(self.tilt)
        zoom = REACH * SCALE * 5 / (5 + depth)
        return ART[0] * SCALE / 2 + side * zoom, ART[1] * SCALE / 2 - up * zoom, depth

    def frame(self, points, dots=(), links=()):
        picture = Image.new("RGB", (ART[0] * SCALE, ART[1] * SCALE), CARD)
        draw = ImageDraw.Draw(picture)
        for start, end in EDGES:
            if start != (0, 0, 0):
                draw.line((self.project(start)[:2], self.project(end)[:2]), fill="#343d4a", width=SCALE)
        origin = self.project((0, 0, 0))[:2]
        for place, name in enumerate(FEATURES):
            tip = self.project([255 if spot == place else 0 for spot in range(3)])[:2]
            draw.line((origin, tip), fill=AXES[name], width=2 * SCALE)
            label = self.project([290 if spot == place else 0 for spot in range(3)])[:2]
            draw.text(label, name, font=self.font, fill=AXES[name], anchor="mm")
        centers = [self.project(color) for color, _ in dots]
        for point, group, grow in links:
            x, y, _ = self.project(point)
            across, down, _ = centers[group]
            end = (x + (across - x) * grow, y + (down - y) * grow)
            draw.line(((x, y), end), fill=LINK_COLORS[group], width=SCALE)
        placed = sorted(
            ((self.project(color), color, age) for color, age in points),
            key=lambda item: -item[0][2],
        )
        for (x, y, depth), color, age in placed:
            grow = 1 + 1.6 * max(0, 1 - age / POP)
            size = DOT * SCALE * grow * 5 / (5 + depth)
            draw.ellipse((x - size, y - size, x + size, y + size), fill=color, outline="#6d7683", width=1)
        for number in sorted(range(len(dots)), key=lambda place: -centers[place][2]):
            color, fall = dots[number]
            x, y, _ = centers[number]
            y -= DROP_HEIGHT * SCALE * (1 - fall)
            draw_big_dot(draw, x, y, BIG_DOT * SCALE, tuple(map(round, color)), number, SCALE)
        return picture.reduce(SCALE)
