import random

from maze.grid import ACTIONS

EXPLORE = 1 / 5


def best_action(knowledge, cell):
    scores = {action: knowledge.get((cell, action), 0) for action in ACTIONS}
    top = max(scores.values())
    return random.choice([action for action, score in scores.items() if score == top])


def choose_action(knowledge, cell, explore=EXPLORE):
    explored = random.choices((True, False), weights=(explore, 1 - explore))[0]
    if explored:
        return random.choice(list(ACTIONS)), True
    return best_action(knowledge, cell), False
