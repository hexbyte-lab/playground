import torch
from torch import nn

from game.paddle import WIDE, WIDTH
from learning.dataset.clues import FEATURES, read_clues
from learning.dataset.tries import LABEL
from learning.regression.network import PointsGuesser

LEARNING_RATE = 0.002
LESSONS, BATCH = 8, 256
SPOTS = 80
WORTH = -1


class Student:
    def __init__(self):
        self.network, self.measure = PointsGuesser(), nn.MSELoss()
        self.optimizer = torch.optim.Adam(self.network.parameters(), LEARNING_RATE)
        self.spots = torch.linspace(WIDE / 2, WIDTH - WIDE / 2, SPOTS)
        self.clues = self.points = None

    def go_back(self, weights):
        self.network.load_state_dict(weights)
        self.optimizer = torch.optim.Adam(self.network.parameters(), LEARNING_RATE)

    def read(self, table):
        self.clues = torch.tensor(table[FEATURES].to_numpy())
        self.points = torch.tensor(table[LABEL].to_numpy())

    def study(self):
        if self.clues is None:
            return
        for _ in range(LESSONS):
            batch = torch.randint(len(self.clues), (BATCH,))
            self.optimizer.zero_grad()
            self.measure(self.network(self.clues[batch]), self.points[batch]).backward()
            self.optimizer.step()

    def guess(self, play):
        clues = torch.from_numpy(read_clues(play)).repeat(SPOTS, 1)
        clues[:, -1] = self.spots / WIDTH
        with torch.no_grad():
            return self.network(clues)

    def landing(self, guesses):
        worth = (guesses - WORTH).clamp(min=0)
        if worth.sum() == 0:
            return self.spots[guesses.argmax()].item()
        return ((worth * self.spots).sum() / worth.sum()).item()
