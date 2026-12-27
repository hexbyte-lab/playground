class LearningCurve:
    def __init__(self):
        self.rounds = []
        self.now = 0

    def update(self, towers):
        self.now = towers

    def finish_round(self):
        self.rounds.append(self.now)
        self.now = 0

    def points(self):
        return self.rounds + [self.now]

    def beaten_in(self, score):
        return next((number for number, towers in enumerate(self.points(), 1) if towers > score), None)
