from functools import lru_cache

from PIL import Image, ImageDraw, ImageFilter, ImageFont

BG = "#0e1116"
CARD = "#171b22"
BORDER = "#2a313c"
TEXT = "#f2f5f9"
MUTED = "#9aa4b2"
ACCENT = "#7c9cff"
GREEN = "#3ddc97"
RED = "#ff6b6b"

CARD_SIZE = (440, 330)
RADIUS = 20
MARGIN = 32
GLOW_STEPS = 10
ICONS = {"rock": "✊", "paper": "✋", "scissors": "✌"}
FONTS = "C:/Windows/Fonts/"


def rounded_mask(size, radius):
    big = Image.new("L", (size[0] * 2, size[1] * 2), 0)
    ImageDraw.Draw(big).rounded_rectangle((0, 0, big.width - 1, big.height - 1), radius * 2, fill=255)
    return big.resize(size, Image.LANCZOS)


CARD_MASK = rounded_mask(CARD_SIZE, RADIUS)
INNER_MASK = rounded_mask((CARD_SIZE[0] - 6, CARD_SIZE[1] - 6), RADIUS - 3)


def frame_card(picture, edge=BORDER):
    card = Image.new("RGB", CARD_SIZE, BG)
    card.paste(edge, (0, 0), CARD_MASK)
    card.paste(picture.crop((3, 3, CARD_SIZE[0] - 3, CARD_SIZE[1] - 3)), (3, 3), INNER_MASK)
    return card


@lru_cache(maxsize=64)
def text_card(text, color=TEXT, size=150, edge=BORDER, caption=""):
    picture = Image.new("RGB", CARD_SIZE, CARD)
    draw = ImageDraw.Draw(picture)
    middle = CARD_SIZE[1] // 2 - (18 if caption else 0)
    font = ImageFont.truetype(FONTS + "seguisb.ttf", size)
    draw.text((CARD_SIZE[0] // 2, middle), text, font=font, fill=color, anchor="mm")
    draw_caption(draw, caption)
    return frame_card(picture, edge)


@lru_cache(maxsize=64)
def hand_card(move, edge=BORDER, caption=""):
    picture = Image.new("RGB", CARD_SIZE, CARD)
    draw = ImageDraw.Draw(picture)
    middle = CARD_SIZE[1] // 2 - (18 if caption else 0)
    font = ImageFont.truetype(FONTS + "seguiemj.ttf", 170)
    draw.text((CARD_SIZE[0] // 2, middle), ICONS[move], font=font, embedded_color=True, anchor="mm")
    draw_caption(draw, caption)
    return frame_card(picture, edge)


def draw_caption(draw, caption):
    font = ImageFont.truetype(FONTS + "segoeui.ttf", 18)
    draw.text((CARD_SIZE[0] // 2, CARD_SIZE[1] - 38), caption, font=font, fill=MUTED, anchor="mm")


def glow_frames(size, color):
    mask = Image.new("L", size, 255)
    ImageDraw.Draw(mask).rounded_rectangle(
        (MARGIN // 2, MARGIN // 2, size[0] - MARGIN // 2, size[1] - MARGIN // 2), RADIUS, fill=0
    )
    mask = mask.filter(ImageFilter.GaussianBlur(MARGIN // 3))
    plain = Image.new("RGB", size, BG)
    lit = Image.composite(Image.new("RGB", size, color), plain, mask)
    return [Image.blend(plain, lit, 1 - step / GLOW_STEPS) for step in range(GLOW_STEPS + 1)]
