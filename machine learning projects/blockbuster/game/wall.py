from dataclasses import dataclass
from functools import cached_property

import pygame

ROWS, COLUMNS = 6, 10
EDGE, TOP, SPACE = 23, 64, 6
WIDE, TALL = 78, 26
WALL_BOTTOM = TOP + ROWS * (TALL + SPACE)


@dataclass(frozen=True)
class Block:
    row: int
    column: int

    @property
    def points(self):
        return 10 * (ROWS - self.row)

    @cached_property
    def area(self):
        x = EDGE + self.column * (WIDE + SPACE)
        return pygame.Rect(x, TOP + self.row * (TALL + SPACE), WIDE, TALL)


BLOCKS = [Block(row, column) for row in range(ROWS) for column in range(COLUMNS)]


def build_wall():
    return dict(enumerate(BLOCKS))


def blocks_near(left, top, size):
    for row in range(max(0, (top - TOP) // (TALL + SPACE)), min(ROWS, (top + size - 1 - TOP) // (TALL + SPACE) + 1)):
        if top - TOP - row * (TALL + SPACE) >= TALL:
            continue
        for column in range(
            max(0, (left - EDGE) // (WIDE + SPACE)),
            min(COLUMNS, (left + size - 1 - EDGE) // (WIDE + SPACE) + 1),
        ):
            if left - EDGE - column * (WIDE + SPACE) < WIDE:
                yield row * COLUMNS + column
