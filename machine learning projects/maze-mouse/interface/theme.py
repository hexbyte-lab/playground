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

MARGIN = 32
HEADER = 96
FOOTER = 58
PADDING = 20
CELL = 60
SHARP = 3
MOUSE_SIZE = 56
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
