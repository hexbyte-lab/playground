import numpy as np

from features.measure import measure
from flock.bird import FLAP
from sky.towers import HEIGHT, SPACING

TOP_SPEED = 2 * abs(FLAP)
LOW = np.array([0, -TOP_SPEED, 0, 0])
HIGH = np.array([HEIGHT, TOP_SPEED, SPACING, HEIGHT])


def normalize(raw):
    return np.clip((raw - LOW) / (HIGH - LOW), 0, 1)


def make_features(birds, towers):
    return normalize(measure(birds, towers))
