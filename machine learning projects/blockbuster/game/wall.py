from dataclasses import dataclass

import pygame

ROWS, COLUMNS = 6, 10
EDGE, TOP, SPACE = 23, 64, 6
WIDE, TALL = 78, 26


@dataclass(frozen=True)
class Block:
    row: int
    column: int

    @property
    def points(self):
        return 10 * (ROWS - self.row)

    @property
    def area(self):
        x = EDGE + self.column * (WIDE + SPACE)
        return pygame.Rect(x, TOP + self.row * (TALL + SPACE), WIDE, TALL)


def build_wall():
    return [Block(row, column) for row in range(ROWS) for column in range(COLUMNS)]
