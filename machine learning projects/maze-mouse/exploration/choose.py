import random

from learning.scores import WAYS
from policy.best import follow_policy

EXPLORE = 1 / 5


def choose_action(scores, cell, explore=EXPLORE):
    explored = random.choices((True, False), weights=(explore, 1 - explore))[0]
    if explored:
        return random.choice(WAYS), True
    return follow_policy(scores, cell), False
