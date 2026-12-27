import random

from learning.scores import WAYS


def best_way(scores, cell, ways=WAYS):
    return max(ways, key=lambda way: scores[cell][WAYS.index(way)])


def follow_policy(scores, cell):
    return best_way(scores, cell, random.sample(WAYS, len(WAYS)))
