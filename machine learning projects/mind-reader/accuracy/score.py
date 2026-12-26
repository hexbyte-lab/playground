from collections import Counter

from dataset.moves import make_pairs
from inference.guess import guess_next

LUCK = 100 / 3


def replay_rounds(history):
    weights = Counter()
    rounds = [None] if history else []
    for last, move in make_pairs(history):
        guess = guess_next(weights, last)
        rounds.append(guess == move if guess else None)
        weights[last, move] += 1
    return rounds


def replay_guesses(history):
    return [right for right in replay_rounds(history) if right is not None]


def running_accuracy(hits):
    right = 0
    line = []
    for total, hit in enumerate(hits, 1):
        right += hit
        line.append(100 * right / total)
    return line
