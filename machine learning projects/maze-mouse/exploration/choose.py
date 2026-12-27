import random

import numpy as np

from learning.scores import WAYS

EXPLORE = 1 / 5


def best_action(scores, cell):
    ways = scores[cell]
    return WAYS[random.choice(np.flatnonzero(ways == ways.max()))]


def choose_action(scores, cell, explore=EXPLORE):
    explored = random.choices((True, False), weights=(explore, 1 - explore))[0]
    if explored:
        return random.choice(WAYS), True
    return best_action(scores, cell), False
