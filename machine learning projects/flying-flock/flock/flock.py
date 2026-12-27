from features.normalize import make_features
from flock.flight import Flight
from neuron.brain import Brain
from threshold.flap import should_flap

FLOCK = 40


class Flock:
    def __init__(self):
        self.brains = [Brain() for _ in range(FLOCK)]
        self.flight = Flight(FLOCK)

    def tick(self):
        rows = make_features(self.flight.birds, self.flight.towers.line).tolist()
        self.flight.tick([
            bird.alive and should_flap(brain.think(row))
            for bird, brain, row in zip(self.flight.birds, self.brains, rows)
        ])
