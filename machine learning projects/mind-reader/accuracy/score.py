from collections import Counter

from dataset.moves import make_pairs
from inference.guess import guess_next

LUCK = 100 / 3


def replay_guesses(history):
    weights = Counter()
    hits = []
    for last, move in make_pairs(history):
        guess = guess_next(weights, last)
        if guess:
            hits.append(guess == move)
        weights[last, move] += 1
    return hits


def running_accuracy(hits):
    right = 0
    line = []
    for total, hit in enumerate(hits, 1):
        right += hit
        line.append(100 * right / total)
    return line
