import numpy as np

from flock.bird import RADIUS
from sky.towers import HEIGHT, TOWER_WIDTH

FEATURES = ("height", "speed", "tower", "gap")


def next_tower(bird, towers):
    return next(tower for tower in towers if tower.x + TOWER_WIDTH > bird.x - RADIUS)


def gap_middle(tower):
    return (tower.top + tower.bottom) / 2


def measure(birds, towers):
    tower = next_tower(birds[0], towers)
    return np.array([
        (
            HEIGHT - bird.y,
            -bird.fall,
            tower.x + TOWER_WIDTH - (bird.x - RADIUS),
            HEIGHT - gap_middle(tower),
        )
        for bird in birds
    ])
