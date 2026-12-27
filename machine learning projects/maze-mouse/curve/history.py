from statistics import mean

SMOOTH = 20


class History:
    def __init__(self):
        self.points = []
        self.curve = []
        self.changes = []

    def add_round(self, points):
        self.points.append(points)
        self.curve.append(mean(self.points[-SMOOTH:]))

    def mark(self, kind):
        self.changes.append((len(self.points), kind))
