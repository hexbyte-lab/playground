import numpy as np
from torch import nn

from game.paddle import WIDTH
from game.wall import BLOCKS
from learning.shots.choice import ANGLES

INPUTS = len(BLOCKS) + 1
NEURONS = 256


def look(blocks, spot):
    seen = np.zeros(INPUTS, np.float32)
    seen[list(blocks)] = 1
    seen[-1] = 2 * spot / WIDTH - 1
    return seen


class ShotValues(nn.Module):
    def __init__(self):
        super().__init__()
        self.layers = nn.Sequential(
            nn.Linear(INPUTS, NEURONS), nn.ReLU(),
            nn.Linear(NEURONS, NEURONS), nn.ReLU(),
            nn.Linear(NEURONS, ANGLES),
        )

    def forward(self, seen):
        return self.layers(seen)
