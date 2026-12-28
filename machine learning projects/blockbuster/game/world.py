import gymnasium as gym
import numpy as np

from game.play import Play
from learning.dataset.clues import FEATURES, read_clues
from learning.reward.points import give


class Blockbuster(gym.Env):
    def __init__(self):
        self.action_space = gym.spaces.Discrete(3)
        self.observation_space = gym.spaces.Box(0, 1, (len(FEATURES),), np.float32)
        self.play = Play()

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        self.play = Play(self.np_random)
        return read_clues(self.play), {"event": None, "blocks": 0}

    def step(self, action):
        self.play.launch()
        self.play.paddle.slide(int(action) - 1)
        event = self.play.tick()
        return read_clues(self.play), give(event), self.play.over, False, {"event": event, "blocks": self.play.broken}
