BEST = 8


def line_up(birds):
    return sorted(range(len(birds)), key=lambda number: birds[number].far, reverse=True)


def pick_best(order):
    return order[:BEST]
