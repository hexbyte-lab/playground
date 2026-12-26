from collections import Counter

from dataset.moves import MOVES, make_pairs


def count_weights(history):
    return Counter(make_pairs(history))


def print_weights(weights):
    print("after".ljust(10) + "".join(move.rjust(10) for move in MOVES))
    for clue in MOVES:
        print(clue.ljust(10) + "".join(str(weights[clue, answer]).rjust(10) for answer in MOVES))
