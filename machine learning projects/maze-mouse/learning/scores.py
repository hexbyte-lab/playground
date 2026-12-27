import numpy as np

from maze.grid import ACTIONS

LEARNING_RATE = 0.2
LOOK_AHEAD = 0.97
WAYS = list(ACTIONS)


def new_scores(size):
    return np.zeros((size, size, len(WAYS)))


def push_score(scores, cell, action, points, following, over):
    way = WAYS.index(action)
    future = 0 if over else scores[following].max()
    before = float(scores[cell][way])
    surprise = float(points + LOOK_AHEAD * future - before)
    scores[cell][way] += LEARNING_RATE * surprise
    return {
        "before": before, "after": float(scores[cell][way]),
        "points": points, "future": float(future), "surprise": surprise,
    }
