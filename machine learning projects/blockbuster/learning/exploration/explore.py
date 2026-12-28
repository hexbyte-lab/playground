import random

SHORTEST, LONGEST = 8, 36


class Explorer:
    def __init__(self):
        self.move, self.left = 0, 0

    def choose(self, play):
        if self.left == 0:
            self.move = random.randint(-1, 1)
            self.left = random.randint(SHORTEST, LONGEST)
        self.left -= 1
        return self.move
