from maze.grid import step
from policy.best import best_way


def walk_policy(scores, maze, start, cheese, cat):
    route = [start]
    while route[-1] != cheese:
        cell = route[-1]
        action = best_way(scores, cell)
        following = step(cell, action)
        if not maze.can_move(cell, action) or following == cat or following in route:
            return None
        route.append(following)
    return route


def count_steps(route):
    return len(route) - 1 if route else None
