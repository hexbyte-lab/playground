import random

SIZE = 10
SHORTCUTS = 12
ACTIONS = {"up": (-1, 0), "down": (1, 0), "left": (0, -1), "right": (0, 1)}


def step(cell, action):
    down, across = ACTIONS[action]
    return cell[0] + down, cell[1] + across


class Maze:
    def __init__(self, size=SIZE, shortcuts=SHORTCUTS):
        self.size = size
        self.doors = set()
        self.blocks = set()
        self.carve()
        self.add_shortcuts(shortcuts)

    def inside(self, cell):
        return 0 <= cell[0] < self.size and 0 <= cell[1] < self.size

    def can_move(self, cell, action):
        following = step(cell, action)
        return following not in self.blocks and frozenset((cell, following)) in self.doors

    def carve(self):
        trail = [(0, 0)]
        seen = {(0, 0)}
        while trail:
            options = [step(trail[-1], action) for action in ACTIONS]
            options = [cell for cell in options if self.inside(cell) and cell not in seen]
            if options:
                cell = random.choice(options)
                self.doors.add(frozenset((trail[-1], cell)))
                seen.add(cell)
                trail.append(cell)
            else:
                trail.pop()

    def walls(self):
        return [
            (cell, action)
            for cell in ((row, column) for row in range(self.size) for column in range(self.size))
            for action in ("down", "right")
            if self.inside(step(cell, action)) and frozenset((cell, step(cell, action))) not in self.doors
        ]

    def add_shortcuts(self, count):
        walls = self.walls()
        for cell, action in random.sample(walls, min(count, len(walls))):
            self.doors.add(frozenset((cell, step(cell, action))))
