from torch import nn

from learning.dataset.clues import FEATURES

NEURONS = 64


class PointsGuesser(nn.Module):
    def __init__(self):
        super().__init__()
        self.layers = nn.Sequential(
            nn.Linear(len(FEATURES), NEURONS), nn.ReLU(),
            nn.Linear(NEURONS, NEURONS), nn.ReLU(),
            nn.Linear(NEURONS, 1),
        )

    def forward(self, clues):
        return self.layers(clues).squeeze(-1)
