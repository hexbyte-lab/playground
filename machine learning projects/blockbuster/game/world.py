import math

import gymnasium as gym
import numpy as np

from game.ball import Ball
from game.paddle import Paddle
from game.wall import build_wall
from learning.physics.landing import fly
from learning.reward.points import pay
from learning.shots.choice import ANGLES, glide, stand
from learning.values.network import INPUTS, look


class Blockbuster(gym.Env):
    def __init__(self):
        self.action_space = gym.spaces.Discrete(ANGLES)
        self.observation_space = gym.spaces.Box(-1, 1, (INPUTS,), np.float32)

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        self.paddle, self.level = Paddle(), 1
        self.new_wall()
        return self.look(), {}

    def new_wall(self):
        ball = Ball(self.paddle, self.level)
        ball.aim(math.radians(self.np_random.choice((-1, 1)) * self.np_random.uniform(12, 35)))
        self.flight = fly(ball, build_wall())

    def look(self):
        return look(self.flight.blocks, self.flight.spot)

    def step(self, angle):
        flight, seen = self.flight, None
        ball, blocks = flight.ball, flight.blocks
        target = stand(flight.spot, angle)
        glide(self.paddle, target, flight.frames)
        _, bounced = ball.move(self.paddle, blocks)
        while not bounced and not ball.lost:
            glide(self.paddle, target)
            _, bounced = ball.move(self.paddle, blocks)
        if not bounced:
            return look(blocks, flight.spot), 0, True, False, {"cleared": False}
        self.flight = fly(ball, blocks)
        paid, cleared = pay(self.flight.broken), self.flight.spot is None
        if cleared:
            self.level += 1
            self.new_wall()
        return self.look(), paid, False, False, {"cleared": cleared}
