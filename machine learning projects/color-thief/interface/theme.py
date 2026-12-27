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

GROUP_COLORS = ("#338ced", "#e76624", "#00a888", "#d28e05", "#e24d8b", "#0aac23", "#9887ef", "#eb6263")

MARGIN = 32
GAP = 20
HEADER = 100
CARD_SIZE = (400, 568)
PADDING = 22
TITLE = 58
FOOTER = 62
CODES = 68
ART = (CARD_SIZE[0] - 2 * PADDING, CARD_SIZE[1] - TITLE - CODES - FOOTER)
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


def draw_big_dot(draw, x, y, radius, color, number, scale):
    draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill="white")
    edge = radius - 1.5 * scale
    draw.ellipse((x - edge, y - edge, x + edge, y + edge), fill=GROUP_COLORS[number])
    core = radius - 4.5 * scale
    draw.ellipse((x - core, y - core, x + core, y + core), fill=color)
    red, green, blue = color
    ink = "#0e1116" if 0.299 * red + 0.587 * green + 0.114 * blue > 140 else "white"
    font = ImageFont.truetype(FONTS + "seguisb.ttf", round(radius * 0.95))
    draw.text((x, y), str(number + 1), font=font, fill=ink, anchor="mm")


def knob_face(fill):
    big = Image.new("RGBA", (112, 112), (0, 0, 0, 0))
    draw = ImageDraw.Draw(big)
    draw.ellipse((8, 8, 104, 104), fill=fill)
    draw.ellipse((36, 36, 76, 76), fill=BG)
    return big.resize((28, 28), Image.LANCZOS)


def loss_line(losses, size=(90, 28)):
    big = Image.new("RGB", (size[0] * 4, size[1] * 4), CARD)
    top = max(losses) or 1
    step = (big.width - 32) / max(1, len(losses) - 1)
    trail = [
        (16 + place * step, big.height - 16 - loss / top * (big.height - 32))
        for place, loss in enumerate(losses)
    ]
    draw = ImageDraw.Draw(big)
    if len(trail) > 1:
        draw.line(trail, fill=ACCENT, width=8, joint="curve")
    x, y = trail[-1]
    draw.ellipse((x - 14, y - 14, x + 14, y + 14), fill=TEXT)
    return big.resize(size, Image.LANCZOS)


def swatch_face(color):
    return round_corners(Image.new("RGB", (20, 20), color), CARD, 6)


@lru_cache(maxsize=64)
def group_badge(color, number):
    big = Image.new("RGB", (112, 112), CARD)
    draw_big_dot(ImageDraw.Draw(big), 56, 56, 52, color, number, 4)
    return big.resize((28, 28), Image.LANCZOS)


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
