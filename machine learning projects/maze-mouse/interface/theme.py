import pygame

BG = "#0e1116"
CARD = "#171b22"
BORDER = "#2a313c"
TEXT = "#f2f5f9"
ACCENT = "#7c9cff"
ACCENT_HOVER = "#9db5ff"
FLOOR = ("#222833", "#262d39")
WALL = "#8b9ac0"
BEST = "#7c9cff"
RANDOM = "#ffb454"
CHEESE_COLOR = "#ffd966"
MUTED = "#9aa4b2"
GOOD = "#3ddc97"
BAD = "#ff6b6b"

MARGIN = 32
HEADER = 96
FOOTER = 58
PADDING = 20
CELL = 60
PANEL = 340
GAP = 20
SHARP = 3
MOUSE_SIZE = 56
TURNS = {"up": 0, "left": 90, "down": 180, "right": 270}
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


def dot_face(color, radius, strength=1):
    big = pygame.Surface((radius * 8, radius * 8), pygame.SRCALPHA)
    pygame.draw.circle(big, color, (radius * 4, radius * 4), radius * 4)
    face = smooth(big, (radius * 2, radius * 2))
    face.set_alpha(round(255 * strength))
    return face


def wall_lines(maze):
    end = maze.size * CELL
    lines = [(0, 0, end, 0), (0, end, end, end), (0, 0, 0, end), (end, 0, end, end)]
    for (row, column), action in maze.walls():
        x, y = (column + 1) * CELL, (row + 1) * CELL
        lines.append((x - CELL, y, x, y) if action == "down" else (x, y - CELL, x, y))
    return lines


def draw_walls(maze, side, color):
    big = pygame.Surface((side * SHARP, side * SHARP), pygame.SRCALPHA)
    for x1, y1, x2, y2 in wall_lines(maze):
        left, top = (x1 + PADDING - 3) * SHARP, (y1 + PADDING - 3) * SHARP
        size = (x2 - x1 + 6) * SHARP, (y2 - y1 + 6) * SHARP
        pygame.draw.rect(big, color, (left, top, *size), border_radius=3 * SHARP)
    return smooth(big, (side, side))


def block_face(size=CELL):
    unit = size * SHARP
    big = pygame.Surface((unit, unit), pygame.SRCALPHA)
    edge = unit // 15
    pygame.draw.rect(big, "#5d6a8c", (edge, edge, unit - 2 * edge, unit - 2 * edge), border_radius=unit // 7)
    pygame.draw.rect(big, WALL, (edge, edge, unit - 2 * edge, unit - 4 * edge), border_radius=unit // 7)
    return smooth(big, (size, size))


def arrow_face(action, strength):
    unit = CELL * SHARP
    big = pygame.Surface((unit, unit), pygame.SRCALPHA)
    middle = unit / 2
    head = [(middle, unit * 0.22), (middle - unit * 0.2, unit * 0.47), (middle + unit * 0.2, unit * 0.47)]
    pygame.draw.polygon(big, ACCENT, head)
    pygame.draw.rect(big, ACCENT, (middle - unit * 0.065, unit * 0.44, unit * 0.13, unit * 0.34), border_radius=unit // 25)
    face = smooth(pygame.transform.rotate(big, TURNS[action]), (CELL, CELL))
    face.set_alpha(round(255 * strength))
    return face


def bubble_face(text, tail, below):
    label = pygame.font.Font(BOLD, 18).render(text, True, BG)
    width, height, point = label.get_width() + 32, 40, 10
    big = pygame.Surface((width * SHARP, (height + point) * SHARP), pygame.SRCALPHA)
    top = point if below else 0
    pygame.draw.rect(big, TEXT, (0, top * SHARP, width * SHARP, height * SHARP), border_radius=14 * SHARP)
    base, tip = (top + 1, 0) if below else (height - 1, height + point)
    corners = [(tail - 9, base), (tail + 9, base), (tail, tip)]
    pygame.draw.polygon(big, TEXT, [(x * SHARP, y * SHARP) for x, y in corners])
    face = smooth(big, (width, height + point))
    face.blit(label, label.get_rect(center=(width / 2, top + height / 2 - 1)))
    return face


def bubble_width(text):
    return pygame.font.Font(BOLD, 18).size(text)[0] + 32


def draw_maze(maze):
    side = maze.size * CELL + 2 * PADDING
    board = rounded_box((side, side), 20, CARD, BORDER)
    for row in range(maze.size):
        for column in range(maze.size):
            tile = (PADDING + column * CELL, PADDING + row * CELL, CELL, CELL)
            pygame.draw.rect(board, FLOOR[(row + column) % 2], tile)
    shadow = draw_walls(maze, side, (5, 7, 10, 170))
    shadow = smooth(smooth(shadow, (side // 4, side // 4)), (side, side))
    board.blit(shadow, (0, 5))
    board.blit(draw_walls(maze, side, WALL), (0, 0))
    for row, column in maze.blocks:
        board.blit(block_face(), (PADDING + column * CELL, PADDING + row * CELL))
    return board


def draw_mouse():
    big = pygame.Surface((480, 480), pygame.SRCALPHA)
    fur, shade, pink, ink = "#e6e1dc", "#cfc8c1", "#ff9fb2", "#1b1f27"

    def oval(color, x1, y1, x2, y2):
        pygame.draw.ellipse(big, color, (x1, y1, x2 - x1, y2 - y1))

    tail = [(240, 370), (236, 400), (252, 420), (246, 446), (228, 460)]
    pygame.draw.lines(big, pink, False, tail, 14)
    for point in tail:
        pygame.draw.circle(big, pink, point, 7)
    for x in (168, 312):
        for y in (222, 346):
            oval(pink, x - 22, y - 16, x + 22, y + 16)
    oval(shade, 158, 176, 322, 392)
    oval(fur, 166, 176, 314, 384)
    oval(fur, 178, 80, 302, 250)
    for x in (174, 306):
        oval(shade, x - 44, 128, x + 44, 216)
        oval(pink, x - 28, 144, x + 28, 200)
    for x in (212, 268):
        oval(ink, x - 11, 120, x + 11, 142)
        oval("white", x - 5, 123, x + 2, 130)
    oval(pink, 227, 66, 253, 92)
    return smooth(big, (MOUSE_SIZE * 2, MOUSE_SIZE * 2))


def draw_cheese():
    big = pygame.Surface((480, 480), pygame.SRCALPHA)
    top, front, hole = "#ffd966", "#f5b93d", "#d99a22"
    pygame.draw.polygon(big, top, [(60, 250), (330, 110), (420, 250)])
    pygame.draw.rect(big, front, (60, 246, 360, 124), border_bottom_left_radius=18, border_bottom_right_radius=18)
    for x, y, radius in ((140, 310, 26), (250, 335, 20), (340, 295, 30)):
        pygame.draw.circle(big, hole, (x, y), radius)
    pygame.draw.ellipse(big, front, (270, 175, 64, 34))
    return smooth(big, (MOUSE_SIZE, MOUSE_SIZE))


def draw_cat():
    big = pygame.Surface((480, 480), pygame.SRCALPHA)
    fur, dark, pink, eye, ink = "#8d87a8", "#6c6688", "#ff9fb2", "#b8f060", "#14171d"
    for side in (-1, 1):
        ear = [(240 + side * x, y) for x, y in ((166, 60), (40, 130), (160, 230))]
        inner = [(240 + side * x, y) for x, y in ((148, 98), (74, 138), (146, 200))]
        pygame.draw.polygon(big, fur, ear)
        pygame.draw.polygon(big, pink, inner)
    pygame.draw.ellipse(big, fur, (62, 110, 356, 310))
    for x in (200, 240, 280):
        pygame.draw.line(big, dark, (x, 122), (x, 172), 14)
    for x in (165, 315):
        pygame.draw.ellipse(big, eye, (x - 40, 212, 80, 68))
        pygame.draw.ellipse(big, ink, (x - 11, 214, 22, 64))
    pygame.draw.polygon(big, pink, [(218, 306), (262, 306), (240, 332)])
    for side in (-1, 1):
        pygame.draw.line(big, ink, (240, 332), (240 + side * 34, 358), 8)
        for y in (312, 340):
            pygame.draw.line(big, "#d8d4e6", (240 + side * 80, y), (240 + side * 200, y + (y - 326)), 7)
    return smooth(big, (MOUSE_SIZE, MOUSE_SIZE))


def way_face(action, color, strength):
    unit = CELL * SHARP
    big = pygame.Surface((unit, unit), pygame.SRCALPHA)
    middle, tip, base, half = unit / 2, unit * 0.1, unit * 0.27, unit * 0.15
    points = [(middle, tip), (middle - half, base), (middle + half, base)]
    pygame.draw.polygon(big, color, points)
    face = smooth(pygame.transform.rotate(big, TURNS[action]), (CELL, CELL))
    face.set_alpha(round(255 * strength))
    return face
