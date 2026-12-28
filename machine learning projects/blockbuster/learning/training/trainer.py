import copy
import queue

import numpy as np
import torch
import torch.multiprocessing as mp

from learning.lookahead.q_learning import learn
from learning.training.games import ManyGames, score
from learning.training.replay import Replay
from learning.values.network import ShotValues

PLAYERS = 3
LEARNING_RATE = 0.0005
BATCH, WARM_UP = 256, 5_000
SHARE, COPY = 50, 1_000
LEAST, FADE = 0.05, 100_000


def explore(shots):
    return max(LEAST, 1 - shots / FADE)


def begin():
    torch.set_num_threads(1)
    np.random.seed()


def ready(running):
    while mp.parent_process().is_alive():
        if running.wait(1):
            return True
    return False


def play_games(network, tries, shots, running):
    begin()
    games = ManyGames()
    while ready(running):
        page = games.play(network, explore(shots.value))
        while ready(running):
            try:
                tries.put(page, timeout=1)
                break
            except queue.Full:
                pass


def study_tries(shared, tries, shots, steps, running):
    begin()
    network, target = copy.deepcopy(shared), copy.deepcopy(shared)
    optimizer = torch.optim.Adam(network.parameters(), LEARNING_RATE)
    replay = Replay()
    while ready(running):
        try:
            replay.add(*tries.get(block=len(replay) < WARM_UP, timeout=1))
            shots.value = replay.count
        except queue.Empty:
            pass
        if len(replay) < WARM_UP:
            continue
        for _ in range(SHARE):
            learn(network, target, optimizer, replay.sample(BATCH))
        steps.value += SHARE
        shared.load_state_dict(network.state_dict())
        if steps.value % COPY == 0:
            target.load_state_dict(network.state_dict())


def score_games(network, shots, scores, running):
    begin()
    while ready(running):
        count = shots.value
        scores.put((count, *score(network)))


class Trainer:
    def __init__(self):
        spawn = mp.get_context("spawn")
        self.network = ShotValues().share_memory()
        self.shots, self.steps = spawn.Value("q", 0), spawn.Value("q", 0)
        self.running, self.results = spawn.Event(), spawn.Queue()
        self.running.set()
        tries = spawn.Queue(8)
        jobs = [(play_games, (self.network, tries, self.shots, self.running))] * PLAYERS
        jobs.append((study_tries, (self.network, tries, self.shots, self.steps, self.running)))
        jobs.append((score_games, (self.network, self.shots, self.results, self.running)))
        self.processes = [spawn.Process(target=job, args=needs, daemon=True) for job, needs in jobs]
        for process in self.processes:
            process.start()

    def new_scores(self):
        found = []
        while True:
            try:
                found.append(self.results.get_nowait())
            except queue.Empty:
                return found

    def stop(self):
        for process in self.processes:
            process.terminate()
        for process in self.processes:
            process.join()
