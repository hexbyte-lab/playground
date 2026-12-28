import numpy as np
import torch

from game.world import Blockbuster
from learning.shots.choice import ANGLES

GAMES, SHOTS = 32, 20
FRESH, LIMIT = 24, 100


def choose(network, seen, explore=0):
    with torch.no_grad():
        angles = network(torch.from_numpy(seen)).argmax(1).numpy()
    wander = np.random.random(len(seen)) < explore
    angles[wander] = np.random.randint(ANGLES, size=wander.sum())
    return angles


class ManyGames:
    def __init__(self):
        self.worlds = [Blockbuster() for _ in range(GAMES)]
        self.seen = np.stack([world.reset()[0] for world in self.worlds])

    def play(self, network, explore):
        pages = []
        for _ in range(SHOTS):
            angles = choose(network, self.seen, explore)
            after, paid, lost, _, _ = zip(*(world.step(angle) for world, angle in zip(self.worlds, angles)))
            after = np.stack(after)
            pages.append((self.seen, angles, np.array(paid), after, np.array(lost)))
            self.seen = np.stack([
                world.reset()[0] if over else seen for world, seen, over in zip(self.worlds, after, lost)
            ])
        return [np.concatenate(part) for part in zip(*pages)]


def score(network):
    worlds = [Blockbuster() for _ in range(FRESH)]
    seen = np.stack([world.reset()[0] for world in worlds])
    shots, playing = np.full(FRESH, LIMIT), list(range(FRESH))
    cleared = 0
    for shot in range(1, LIMIT + 1):
        still = []
        for game, angle in zip(playing, choose(network, seen[playing])):
            seen[game], _, lost, _, news = worlds[game].step(angle)
            if news["cleared"]:
                shots[game] = shot
                cleared += 1
            elif not lost:
                still.append(game)
        playing = still
        if not playing:
            break
    return float(shots.mean()), 100 * cleared / FRESH
