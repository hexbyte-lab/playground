import pygame

from sky.towers import HEIGHT, TOWER_WIDTH, WIDTH

BG = "#0e1116"
CARD = "#171b22"
BORDER = "#2a313c"
SOFT = "#222833"
TEXT = "#f2f5f9"
MUTED = "#9aa4b2"
ACCENT = "#7c9cff"
ACCENT_HOVER = "#9db5ff"
SKY = ("#1a2440", "#33476f")
STONE = "#8b9ac0"
STONE_LIGHT = "#a9b6d6"
STONE_DARK = "#66749b"
WINDOW_LIGHT = "#ffd966"
FEATHERS = "#ffd966"
GOOD = "#3ddc97"
BAD = "#ff6b6b"
SENSES = {"height": "#3ddc97", "speed": "#ffb454", "tower": "#5fd4ff", "gap": "#ff9fb2"}

SHARP = 3
BIRD_SIZE = 48
FONT = "C:/Windows/Fonts/segoeui.ttf"
BOLD = "C:/Windows/Fonts/seguisb.ttf"


def smooth(big, size):
    return pygame.transform.smoothscale(big, size)


def rounded_box(size, radius, fill, edge=None):
    big = pygame.Surface((size[0] * SHARP, size[1] * SHARP), pygame.SRCALPHA)
    pygame.draw.rect(big, edge or fill, big.get_rect(), border_radius=radius * SHARP)
    if edge:
        inner = big.get_rect().inflate(-2 * SHARP, -2 * SHARP)
        pygame.draw.rect(big, fill, inner, border_radius=(radius - 1) * SHARP)
    return smooth(big, size)


def button_face(text, fill, color, edge=None):
    label = pygame.font.Font(BOLD, 21).render(text, True, color)
    face = rounded_box((label.get_width() + 44, 44), 22, fill, edge)
    face.blit(label, label.get_rect(center=(face.get_width() / 2, 21)))
    return face


def dot_face(color, radius):
    big = pygame.Surface((radius * 8, radius * 8), pygame.SRCALPHA)
    pygame.draw.circle(big, color, (radius * 4, radius * 4), radius * 4)
    return smooth(big, (radius * 2, radius * 2))


def draw_sky():
    face = pygame.Surface((WIDTH, HEIGHT))
    top, bottom = (pygame.Color(color) for color in SKY)
    for y in range(HEIGHT):
        pygame.draw.line(face, top.lerp(bottom, y / HEIGHT), (0, y), (WIDTH, y))
    return face


def round_corners(size, radius):
    big = pygame.Surface((size[0] * SHARP, size[1] * SHARP), pygame.SRCALPHA)
    big.fill(BG)
    pygame.draw.rect(big, (0, 0, 0, 0), big.get_rect(), border_radius=radius * SHARP)
    return smooth(big, size)


def tower_face():
    big = pygame.Surface((TOWER_WIDTH * SHARP, HEIGHT * SHARP), pygame.SRCALPHA)

    def block(color, x, y, width, height, radius=0):
        area = [side * SHARP for side in (x, y, width, height)]
        pygame.draw.rect(big, color, area, border_radius=radius * SHARP)

    block(STONE, 7, 30, TOWER_WIDTH - 14, HEIGHT)
    block(STONE_DARK, TOWER_WIDTH - 21, 30, 14, HEIGHT)
    for number in range(3):
        block(STONE, number * 28, 0, 20, 20, 3)
    block(STONE, 0, 13, TOWER_WIDTH, 21, 4)
    block(STONE_LIGHT, 0, 13, TOWER_WIDTH, 5, 2)
    for y in range(66, HEIGHT, 84):
        block(STONE_DARK, 27, y, 16, 28, 8)
        block(WINDOW_LIGHT, 29, y + 3, 12, 24, 6)
    return smooth(big, (TOWER_WIDTH, HEIGHT))


def shadowed(font, text, color=TEXT):
    face = font.render(text, True, color)
    big = pygame.Surface((face.get_width() + 3, face.get_height() + 3), pygame.SRCALPHA)
    big.blit(font.render(text, True, BG), (2, 3))
    big.blit(face, (0, 0))
    return big


def flock_colors(count):
    colors = []
    for number in range(count):
        color = pygame.Color(0)
        strong, light = ((90, 64), (75, 80), (60, 52))[number % 3]
        color.hsla = (360 * number / count, strong, light, 100)
        colors.append(tuple(color)[:3])
    return colors


def draw_bird(color, wing_up):
    big = pygame.Surface((480, 480), pygame.SRCALPHA)
    body = pygame.Color(color)
    wing = body.lerp("#000000", 0.22)
    pygame.draw.polygon(big, wing, [(120, 240), (30, 185), (44, 285)])
    pygame.draw.ellipse(big, body, (85, 130, 300, 230))
    pygame.draw.polygon(big, "#ff8a3d", [(368, 215), (450, 250), (366, 282)])
    pygame.draw.circle(big, "white", (315, 205), 36)
    pygame.draw.circle(big, "#14171d", (326, 207), 18)
    tip = 100 if wing_up else 370
    pygame.draw.polygon(big, wing, [(150, 235), (270, 235), (165, tip)])
    pygame.draw.circle(big, wing, (210, 235), 60)
    return smooth(big, (BIRD_SIZE * 2, BIRD_SIZE * 2))
