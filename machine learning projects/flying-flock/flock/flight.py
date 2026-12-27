from flock.bird import Bird
from sky.towers import Towers


class Flight:
    def __init__(self, size):
        self.towers = Towers()
        self.birds = [Bird() for _ in range(size)]

    def over(self):
        return not any(bird.alive for bird in self.birds)

    def tick(self, flaps):
        self.towers.slide()
        for bird, flap in zip(self.birds, flaps):
            if bird.alive:
                bird.move(flap)
                bird.check(self.towers.line)
