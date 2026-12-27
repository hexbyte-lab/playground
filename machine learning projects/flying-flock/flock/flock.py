from exploration.change import next_brains
from features.normalize import make_features
from flock.flight import Flight
from neuron.brain import Brain
from ranking.rank import line_up, pick_best
from threshold.flap import should_flap

FLOCK = 40


class Flock:
    def __init__(self, brains=None):
        self.brains = brains or [Brain() for _ in range(FLOCK)]
        self.flight = Flight(FLOCK)

    def tick(self):
        rows = make_features(self.flight.birds, self.flight.towers.line).tolist()
        self.flight.tick([
            bird.alive and should_flap(brain.think(row))
            for bird, brain, row in zip(self.flight.birds, self.brains, rows)
        ])

    def ranking(self):
        return line_up(self.flight.birds)

    def next_flock(self):
        best = [self.brains[number] for number in pick_best(self.ranking())]
        return Flock(next_brains(best, FLOCK))
