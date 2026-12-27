from functools import lru_cache

from PIL import Image, ImageDraw, ImageFont, ImageOps

BG = "#0e1116"
CARD = "#171b22"
BOARD = "#222833"
BORDER = "#2a313c"
TEXT = "#f2f5f9"
MUTED = "#9aa4b2"
ACCENT = "#7c9cff"
ACCENT_HOVER = "#9db5ff"
AXES = {"red": "#ff6b6b", "green": "#3ddc97", "blue": "#7c9cff"}

MARGIN = 36
GAP = 24
HEADER = 104
CARD_SIZE = (440, 520)
PADDING = 22
TITLE = 58
FOOTER = 62
ART = (CARD_SIZE[0] - 2 * PADDING, CARD_SIZE[1] - TITLE - FOOTER)
FONTS = "C:/Windows/Fonts/"


@lru_cache(maxsize=32)
def rounded_mask(size, radius):
    big = Image.new("L", (size[0] * 4, size[1] * 4), 0)
    ImageDraw.Draw(big).rounded_rectangle((0, 0, big.width - 1, big.height - 1), radius * 4, fill=255)
    return big.resize(size, Image.LANCZOS)


def rounded_box(size, radius, fill, behind, edge=None):
    box = Image.new("RGB", size, behind)
    box.paste(edge or fill, (0, 0), rounded_mask(size, radius))
    if edge:
        inner = (size[0] - 2, size[1] - 2)
        box.paste(fill, (1, 1), rounded_mask(inner, radius - 1))
    return box


def round_corners(picture, behind, radius=12):
    card = Image.new("RGB", picture.size, behind)
    card.paste(picture, (0, 0), rounded_mask(picture.size, radius))
    return card


def fit_picture(picture):
    return ImageOps.contain(picture, ART, Image.LANCZOS)


def button_face(text, fill, color, edge=None):
    font = ImageFont.truetype(FONTS + "seguisb.ttf", 16)
    size = (round(font.getlength(text)) + 44, 44)
    face = rounded_box(size, 22, fill, BG, edge)
    ImageDraw.Draw(face).text((size[0] / 2, size[1] / 2 - 1), text, font=font, fill=color, anchor="mm")
    return face


@lru_cache(maxsize=4096)
def dot_sprite(color, radius, ring):
    side = (radius + ring + 1) * 2
    big = Image.new("RGBA", (side * 4, side * 4), (255, 255, 255, 0))
    draw = ImageDraw.Draw(big)
    middle = side * 2
    outer = (radius + ring) * 4
    inner = radius * 4
    light = (255, 255, 255, 255) if ring > 1 else (255, 255, 255, 90)
    draw.ellipse((middle - outer, middle - outer, middle + outer, middle + outer), fill=light)
    draw.ellipse((middle - inner, middle - inner, middle + inner, middle + inner), fill=color + (255,))
    return big.resize((side, side), Image.LANCZOS)
