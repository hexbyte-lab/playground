import math
from statistics import mean

from clustering.groups import join_groups

MAX_EPOCHS = 100


def measure_loss(points, dots, groups):
    return mean(math.dist(point, dots[group]) ** 2 for point, group in zip(points, groups))


def move_dots(points, dots, groups):
    members = [[] for _ in dots]
    for point, group in zip(points, groups):
        members[group].append(point)
    farthest = sorted(
        zip(points, groups), key=lambda pair: -math.dist(pair[0], dots[pair[1]])
    )
    lonely = iter(dict.fromkeys(point for point, group in farthest if point != dots[group]))
    return [
        tuple(mean(column) for column in zip(*group)) if group else next(lonely, dot)
        for dot, group in zip(dots, members)
    ]


def run_epochs(points, dots):
    groups = join_groups(points, dots)
    history = [(dots, groups, measure_loss(points, dots, groups))]
    while len(history) <= MAX_EPOCHS:
        moved = move_dots(points, dots, groups)
        if moved == dots:
            break
        dots = moved
        groups = join_groups(points, dots)
        history.append((dots, groups, measure_loss(points, dots, groups)))
    return history
