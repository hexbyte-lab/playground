from copy import copy
from dataclasses import dataclass

import pygame

from game.ball import FASTEST, REACH, Ball
from game.paddle import HEIGHT, TALL, WIDTH


class Floor:
    x = WIDTH / 2
    area = pygame.Rect(-WIDTH, HEIGHT - 44, 3 * WIDTH, TALL)


@dataclass
class Flight:
    ball: Ball
    blocks: dict
    broken: int
    frames: int
    spot: float | None
    path: list


def fly(ball, blocks, trace=False):
    ball, blocks = copy(ball), dict(blocks)
    broken, frames, path = 0, 0, []
    while True:
        before = copy(ball) if ball.y > REACH - FASTEST else None
        hits, bounced = ball.move(Floor, blocks)
        frames += 1
        if trace:
            path.append((ball.x, ball.y))
        if bounced:
            return Flight(before, blocks, broken, frames, ball.spot, path)
        broken += len(hits)
        if not blocks:
            return Flight(ball, blocks, broken, frames, None, path)
