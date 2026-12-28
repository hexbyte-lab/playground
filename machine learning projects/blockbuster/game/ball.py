import math

import pygame

from game.paddle import HEIGHT, WIDE, WIDTH
from game.wall import WALL_BOTTOM, blocks_near

RADIUS = 9
START, FASTEST = 6.5, 12
STEP = 3
WIDEST_ANGLE = math.radians(60)
REACH = HEIGHT - 80


class Ball:
    def __init__(self, paddle, level):
        self.speed = min(FASTEST, START + 0.6 * (level - 1))
        self.across = self.down = self.touch = self.spot = 0
        self.rest(paddle)

    @property
    def area(self):
        return pygame.Rect(round(self.x - RADIUS), round(self.y - RADIUS), 2 * RADIUS, 2 * RADIUS)

    @property
    def lost(self):
        return self.y - RADIUS > HEIGHT

    def rest(self, paddle):
        self.x, self.y = paddle.x, paddle.area.top - RADIUS

    def aim(self, angle):
        self.across, self.down = math.sin(angle), -math.cos(angle)

    def move(self, paddle, blocks):
        hits, bounced = [], False
        steps = math.ceil(self.speed / STEP)
        for _ in range(steps):
            hits += self.shift(self.speed / steps, blocks)
            if self.down > 0 and self.y > REACH and self.area.colliderect(paddle.area) and self.y < paddle.area.bottom:
                self.y = paddle.area.top - RADIUS
                self.spot = self.x
                self.touch = max(-1, min(1, (self.x - paddle.x) / (WIDE / 2)))
                self.aim(WIDEST_ANGLE * self.touch)
                self.speed = min(FASTEST, self.speed + 0.08)
                bounced = True
        return hits, bounced

    def shift(self, length, blocks):
        hits = []
        before = self.x
        self.x += self.across * length
        block = self.touching(blocks)
        if block is not None:
            hits.append(blocks.pop(block))
            self.x, self.across = before, -self.across
        if self.x < RADIUS or self.x > WIDTH - RADIUS:
            self.across = abs(self.across) if self.x < RADIUS else -abs(self.across)
            self.x = max(RADIUS, min(WIDTH - RADIUS, self.x))
        before = self.y
        self.y += self.down * length
        block = self.touching(blocks)
        if block is not None:
            hits.append(blocks.pop(block))
            self.y, self.down = before, -self.down
        if self.y < RADIUS:
            self.y, self.down = RADIUS, abs(self.down)
        return hits

    def touching(self, blocks):
        left, top = round(self.x - RADIUS), round(self.y - RADIUS)
        if top > WALL_BOTTOM:
            return None
        found = [number for number in blocks_near(left, top, 2 * RADIUS) if number in blocks]
        if len(found) < 2:
            return found[0] if found else None
        center = left + RADIUS, top + RADIUS
        return min(found, key=lambda number: math.dist(blocks[number].area.center, center))
