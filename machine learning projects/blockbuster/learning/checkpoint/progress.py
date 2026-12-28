from collections import deque

RECENT = 100
EVERY = 10
SLIP = 5


class Progress:
    def __init__(self):
        self.recent = deque(maxlen=RECENT)
        self.caught, self.walls = [], []
        self.tries, self.bounces = 0, 0
        self.record, self.returns, self.settled = None, [], 0

    def tried(self, bounced):
        self.tries += 1
        self.bounces += bounced
        self.recent.append(bounced)
        if self.tries % EVERY == 0:
            self.caught.append(100 * sum(self.recent) / len(self.recent))
            return True
        return False

    def mark_record(self):
        self.record = len(self.caught) - 1

    def slipped(self, best):
        return self.tries >= self.settled and self.caught[-1] <= best - SLIP

    def mark_return(self):
        self.returns.append(len(self.caught) - 1)
        self.settled = self.tries + RECENT

    def cleared(self):
        self.walls.append(self.bounces)
        self.bounces = 0

    def new_game(self):
        self.bounces = 0
