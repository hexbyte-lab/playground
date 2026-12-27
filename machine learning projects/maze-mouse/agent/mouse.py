from exploration.choose import EXPLORE, choose_action
from learning.scores import new_scores, push_score
from maze.grid import step

START = (0, 0)


class Mouse:
    def __init__(self, maze, cell=START):
        self.maze = maze
        self.cell = cell
        self.scores = new_scores(maze.size)
        self.points = 0

    def choose(self, explore=EXPLORE):
        return choose_action(self.scores, self.cell, explore)

    def feel(self, before, action, points, over):
        self.points += points
        return push_score(self.scores, before, action, points, self.cell, over)

    def go_home(self):
        self.cell = START
        self.points = 0

    def move(self, action):
        if not self.maze.can_move(self.cell, action):
            return False
        self.cell = step(self.cell, action)
        return True
