from dataset.moves import MOVES


def guess_next(weights, last):
    if not any(weights[last, move] for move in MOVES):
        return None

    def strength(move):
        overall = sum(weights[clue, move] for clue in MOVES)
        return weights[last, move], overall

    return max(MOVES, key=strength)
