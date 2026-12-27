import random
from collections import deque

from maze.grid import ACTIONS, Maze, step


def find_path(maze, start, goal, avoid=None):
    came_from = {start: None}
    line = deque([start])
    while line:
        cell = line.popleft()
        if cell == goal:
            path = []
            while cell:
                path.append(cell)
                cell = came_from[cell]
            return path[::-1]
        for action in ACTIONS:
            following = step(cell, action)
            if maze.can_move(cell, action) and following not in came_from and following != avoid:
                came_from[following] = cell
                line.append(following)
    return None


def build_world(start):
    while True:
        maze = Maze()
        cheese = (maze.size - 1, maze.size - 1)
        spots = find_path(maze, start, cheese)[3:-2]
        spots = [spot for spot in spots if find_path(maze, start, cheese, avoid=spot)]
        if spots:
            return maze, cheese, random.choice(spots)
