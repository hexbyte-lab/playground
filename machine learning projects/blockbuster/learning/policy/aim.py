import numpy as np

from game.paddle import WIDE

PARTS = 9
REACH = 0.7
SIDES, STEP = 8, 60
FULL, FEW = 30, 8
RATE = 0.02
SURE, HALF = 0.01, 800


class Aim:
    def __init__(self):
        self.pay = np.zeros((2 * SIDES + 1, 3, PARTS))
        self.seen = np.zeros_like(self.pay)
        self.centers = np.linspace(-REACH, REACH, PARTS)
        self.learned, self.frozen = 0, False

    @property
    def explore(self):
        chance = 0.5 ** (self.learned / HALF)
        return 0 if self.frozen or chance < SURE else chance

    def place(self, x, blocks):
        ways = np.array([block.area.centerx for block in blocks]) - x
        nearest = ways[np.abs(ways).argmin()]
        side = int(np.clip(np.round(nearest / STEP), -SIDES, SIDES)) + SIDES
        return side, 0 if len(blocks) > FULL else 1 if len(blocks) > FEW else 2

    def choose(self, place):
        if np.random.random() < self.explore:
            return int(np.random.randint(PARTS))
        row = self.pay[place]
        return int(np.random.choice(np.flatnonzero(row == row.max())))

    def offset(self, part):
        return self.centers[part] * WIDE / 2

    def part(self, touch):
        return int(np.abs(self.centers - touch).argmin())

    def learn(self, place, part, pay):
        spot = (*place, part)
        self.seen[spot] += 1
        self.pay[spot] += max(RATE, 1 / self.seen[spot]) * (pay - self.pay[spot])
        self.learned += 1
