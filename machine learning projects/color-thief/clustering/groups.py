import math
import random

GROUPS = 5
FEWEST = 2
MOST = 8


def drop_dots(count=GROUPS):
    return [tuple(random.randint(0, 255) for _ in range(3)) for _ in range(count)]


def closest_dot(point, dots):
    return min(range(len(dots)), key=lambda place: math.dist(point, dots[place]))


def join_groups(points, dots):
    return [closest_dot(point, dots) for point in points]
