import math

import pygame

from game.paddle import HEIGHT, WIDE, WIDTH

RADIUS = 9
START, FASTEST = 6.5, 12
STEP = 3
WIDEST_ANGLE = math.radians(60)


class Ball:
    def __init__(self, paddle, level):
        self.speed = min(FASTEST, START + 0.6 * (level - 1))
        self.across = self.down = 0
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
        hits = []
        steps = math.ceil(self.speed / STEP)
        for _ in range(steps):
            hits += self.shift(self.speed / steps, blocks)
            if self.down > 0 and self.area.colliderect(paddle.area) and self.y < paddle.area.bottom:
                self.y = paddle.area.top - RADIUS
                self.aim(WIDEST_ANGLE * max(-1, min(1, (self.x - paddle.x) / (WIDE / 2))))
                self.speed = min(FASTEST, self.speed + 0.08)
        return hits

    def shift(self, length, blocks):
        hits = []
        before = self.x
        self.x += self.across * length
        block = self.touching(blocks)
        if block:
            blocks.remove(block)
            hits.append(block)
            self.x, self.across = before, -self.across
        if self.x < RADIUS or self.x > WIDTH - RADIUS:
            self.across = abs(self.across) if self.x < RADIUS else -abs(self.across)
            self.x = max(RADIUS, min(WIDTH - RADIUS, self.x))
        before = self.y
        self.y += self.down * length
        block = self.touching(blocks)
        if block:
            blocks.remove(block)
            hits.append(block)
            self.y, self.down = before, -self.down
        if self.y < RADIUS:
            self.y, self.down = RADIUS, abs(self.down)
        return hits

    def touching(self, blocks):
        area = self.area
        found = [block for block in blocks if area.colliderect(block.area)]
        return min(found, key=lambda block: math.dist(block.area.center, area.center), default=None)
