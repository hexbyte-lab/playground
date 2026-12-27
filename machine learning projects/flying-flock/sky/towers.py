import random

WIDTH = 880
HEIGHT = 600
SPEED = 3.5
TOWER_WIDTH = 76
OPENING = 180
SPACING = 300
EDGE = 70


class Tower:
    def __init__(self, x):
        self.x = x
        self.top = random.uniform(EDGE, HEIGHT - EDGE - OPENING)
        self.bottom = self.top + OPENING

    def hits(self, x, y, radius):
        near_x = max(self.x, min(x, self.x + TOWER_WIDTH))
        for start, end in ((0, self.top), (self.bottom, HEIGHT)):
            near_y = max(start, min(y, end))
            if (x - near_x) ** 2 + (y - near_y) ** 2 < radius ** 2:
                return True
        return False


class Towers:
    def __init__(self):
        self.line = [Tower(WIDTH * 0.75)]
        self.fill()

    def fill(self):
        while self.line[-1].x < WIDTH:
            self.line.append(Tower(self.line[-1].x + SPACING))

    def slide(self):
        for tower in self.line:
            tower.x -= SPEED
        if self.line[0].x < -TOWER_WIDTH:
            self.line.pop(0)
        self.fill()
