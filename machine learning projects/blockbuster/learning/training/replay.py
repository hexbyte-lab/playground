import numpy as np
import torch

from learning.values.network import INPUTS

SIZE = 200_000


class Replay:
    def __init__(self):
        self.seen, self.after = (np.zeros((SIZE, INPUTS), np.float32) for _ in range(2))
        self.angle = np.zeros(SIZE, np.int64)
        self.paid, self.lost = (np.zeros(SIZE, np.float32) for _ in range(2))
        self.count = 0

    def __len__(self):
        return min(self.count, SIZE)

    def add(self, seen, angle, paid, after, lost):
        spots = np.arange(self.count, self.count + len(angle)) % SIZE
        self.seen[spots], self.angle[spots], self.paid[spots] = seen, angle, paid
        self.after[spots], self.lost[spots] = after, lost
        self.count += len(angle)

    def sample(self, size):
        rows = np.random.randint(len(self), size=size)
        return [torch.from_numpy(part[rows]) for part in (self.seen, self.angle, self.paid, self.after, self.lost)]
