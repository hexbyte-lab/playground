import random

import pandas as pd

from learning.dataset.clues import FEATURES

LABEL = "points"
MOMENTS = 6
KEPT = 24_000
PAGE = 20


class Tries:
    def __init__(self):
        self.table = pd.DataFrame(columns=[*FEATURES, LABEL], dtype="float32")
        self.fresh, self.count, self.bounced = [], 0, 0
        self.spots = []

    def add(self, falling, points):
        stood = falling[-1][-1]
        for clues in random.choices(falling, k=MOMENTS):
            self.fresh.append([*clues[:-1], stood, points])
        self.spots.append((stood, random.choice(falling)[0], points > 0))
        self.count += 1
        self.bounced += points > 0
        if self.count % PAGE == 0:
            page = pd.DataFrame(self.fresh, columns=self.table.columns, dtype="float32")
            self.table = pd.concat([self.table, page], ignore_index=True).tail(KEPT)
            self.fresh = []
            return True
        return False
