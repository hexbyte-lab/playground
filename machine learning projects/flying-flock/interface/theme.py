from functools import lru_cache

import pygame

BG = "#0b0f1a"
CARD = "#131a2a"
BORDER = "#26314a"
SOFT = "#202a40"
TEXT = "#f3f6fc"
MUTED = "#9aa8c4"
ACCENT = "#7c9cff"
ACCENT_HOVER = "#9db5ff"
GOOD = "#3ddc97"
BAD = "#ff6b6b"
FEATHERS = "#ffd966"
GLASS = (11, 15, 26, 190)
SENSES = {"height": "#3ddc97", "speed": "#ffb454", "tower": "#5fd4ff", "gap": "#ff9fb2"}

SHARP = 3
RADIUS = 18
BIRD_SIZE = 48
FONT = "C:/Windows/Fonts/segoeui.ttf"
BOLD = "C:/Windows/Fonts/seguisb.ttf"


def smooth(big, size):
    return pygame.transform.smoothscale(big, size)


def blend(color, other, amount):
    return pygame.Color(color).lerp(other, max(0, min(1, amount)))


@lru_cache(maxsize=None)
def font(size, bold=False):
    return pygame.font.Font(BOLD if bold else FONT, size)


@lru_cache(maxsize=512)
def words(text, size, bold=False, color=TEXT):
    return font(size, bold).render(text, True, color)


def write(view, text, size, bold=False, color=TEXT, **place):
    face = words(text, size, bold, color)
    return view.blit(face, face.get_rect(**place))


@lru_cache(maxsize=2048)
def rounded_box(size, radius, fill, edge=None):
    big = pygame.Surface((size[0] * SHARP, size[1] * SHARP), pygame.SRCALPHA)
    pygame.draw.rect(big, edge or fill, big.get_rect(), border_radius=radius * SHARP)
    if edge:
        inner = big.get_rect().inflate(-2 * SHARP, -2 * SHARP)
        pygame.draw.rect(big, fill, inner, border_radius=(radius - 1) * SHARP)
    return smooth(big, size)


@lru_cache(maxsize=1024)
def dot_face(color, radius):
    big = pygame.Surface((radius * 8, radius * 8), pygame.SRCALPHA)
    pygame.draw.circle(big, color, (radius * 4, radius * 4), radius * 4)
    return smooth(big, (radius * 2, radius * 2))


def card_face(size, title):
    face = rounded_box(size, RADIUS, CARD, BORDER).copy()
    write(face, title, 19, True, midleft=(22, 28))
    return face


def bar(view, color, area):
    size = max(6, round(area.width)), area.height
    view.blit(rounded_box(size, area.height // 2, color), area.topleft)


@lru_cache(maxsize=256)
def pill(text, size=18, fill=GLASS, color=TEXT, tall=36):
    label = words(text, size, True, color)
    face = rounded_box((label.get_width() + 32, tall), tall // 2, fill).copy()
    face.blit(label, label.get_rect(center=(face.get_width() / 2, tall / 2 - 1)))
    return face


@lru_cache(maxsize=8)
def key_hint(before, key, after):
    parts = words(before, 20, True), words(key, 17, True, BG), words(after, 20, True)
    cap = rounded_box((parts[1].get_width() + 24, 30), 8, TEXT).copy()
    cap.blit(parts[1], parts[1].get_rect(center=(cap.get_width() / 2, 14)))
    faces = parts[0], cap, parts[2]
    wide = sum(face.get_width() for face in faces) + 20 + 44
    hint = rounded_box((wide, 54), 27, GLASS).copy()
    x = 22
    for face in faces:
        hint.blit(face, face.get_rect(midleft=(x, 27 if face is cap else 26)))
        x += face.get_width() + 10
    return hint


def round_corners(size, radius):
    big = pygame.Surface((size[0] * SHARP, size[1] * SHARP), pygame.SRCALPHA)
    big.fill(BG)
    pygame.draw.rect(big, BORDER, big.get_rect(), border_radius=radius * SHARP)
    inner = big.get_rect().inflate(-2 * SHARP, -2 * SHARP)
    pygame.draw.rect(big, (0, 0, 0, 0), inner, border_radius=(radius - 1) * SHARP)
    return smooth(big, size)


def flock_colors(count):
    colors = []
    for number in range(count):
        color = pygame.Color(0)
        strong, light = ((90, 66), (75, 81), (65, 58))[number % 3]
        color.hsla = (360 * number / count, strong, light, 100)
        colors.append(tuple(color)[:3])
    return colors


def draw_bird(color, wing_up):
    big = pygame.Surface((480, 480), pygame.SRCALPHA)
    body = pygame.Color(color)
    edge, wing, belly = body.lerp("#10162a", 0.7), body.lerp("#10162a", 0.24), body.lerp("white", 0.45)
    tail = [(128, 236), (34, 176), (58, 232), (30, 284), (132, 276)]
    beak = [(362, 212), (452, 246), (360, 284)]
    for spread, tail_color, beak_color, body_color in ((12, edge, edge, edge), (0, wing, "#ff9a4d", body)):
        for points, ink in ((tail, tail_color), (beak, beak_color)):
            pygame.draw.polygon(big, ink, points)
            if spread:
                pygame.draw.lines(big, ink, True, points, spread * 2)
        pygame.draw.ellipse(big, body_color, (90 - spread, 126 - spread, 292 + 2 * spread, 236 + 2 * spread))
    pygame.draw.ellipse(big, belly, (150, 252, 190, 98))
    pygame.draw.line(big, "#d9702b", (370, 248), (440, 247), 6)
    pygame.draw.circle(big, "white", (308, 204), 38)
    pygame.draw.circle(big, "#10162a", (319, 206), 20)
    pygame.draw.circle(big, "white", (326, 198), 7)
    tip = (138, 84) if wing_up else (138, 372)
    feather = [(146, 226), (276, 226), (232, (226 + tip[1]) / 2 + (0 if wing_up else 20)), tip]
    pygame.draw.polygon(big, edge, feather)
    pygame.draw.lines(big, edge, True, feather, 18)
    pygame.draw.circle(big, edge, (212, 228), 66)
    pygame.draw.polygon(big, wing, feather)
    pygame.draw.circle(big, wing, (212, 228), 57)
    return smooth(big, (BIRD_SIZE * 2, BIRD_SIZE * 2))
