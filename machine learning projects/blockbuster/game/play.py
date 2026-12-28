import math
import random

from game.ball import Ball
from game.paddle import Paddle
from game.wall import build_wall

LIVES = 3


class Play:
    def __init__(self):
        self.paddle = Paddle()
        self.score, self.lives, self.level = 0, LIVES, 1
        self.over = False
        self.set_up()

    def set_up(self):
        self.blocks = build_wall()
        self.new_ball()

    def new_ball(self):
        self.ball = Ball(self.paddle, self.level)
        self.flying = False

    def launch(self):
        if not self.flying and not self.over:
            self.ball.aim(math.radians(random.choice((-1, 1)) * random.uniform(12, 35)))
            self.flying = True

    def tick(self):
        if not self.flying:
            self.ball.rest(self.paddle)
            return
        hits = self.ball.move(self.paddle, self.blocks)
        self.score += sum(block.points for block in hits)
        if not self.blocks:
            self.level += 1
            self.set_up()
        elif self.ball.lost:
            self.lives -= 1
            self.over = self.lives == 0
            self.new_ball()
