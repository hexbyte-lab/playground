from exploration.choose import choose_action
from maze.grid import step

START = (0, 0)


class Mouse:
    def __init__(self, maze, cell=START):
        self.maze = maze
        self.cell = cell
        self.knowledge = {}

    def choose(self):
        return choose_action(self.knowledge, self.cell)

    def move(self, action):
        if not self.maze.can_move(self.cell, action):
            return False
        self.cell = step(self.cell, action)
        return True
