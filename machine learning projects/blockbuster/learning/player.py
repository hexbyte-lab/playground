import torch

from game.play import Play
from learning.physics.landing import fly
from learning.reward.points import pay
from learning.shots.choice import glide, stand
from learning.values.network import look


class Player:
    def __init__(self, network):
        self.network = network
        self.landings, self.rewards = [], []
        self.new_game()

    def new_game(self):
        self.play = Play()
        self.flight = self.target = self.angle = self.values = None
        self.guess = self.paid = self.lookahead = None
        self.age = 0

    def step(self):
        if not self.play.flying:
            self.play.launch()
            self.plan(self.paid)
        if self.target is not None:
            glide(self.play.paddle, self.target)
        level = self.play.level
        event = self.play.tick()
        self.age += 1
        if event == "hit":
            self.landings.append((self.flight.spot, self.play.ball.spot))
            self.finish_shot()
            self.plan()
        elif self.play.level > level:
            self.finish_shot()
        elif event == "miss":
            self.guess = self.paid = None
        return event

    def finish_shot(self):
        if self.shot:
            self.rewards.append(pay(self.flight.broken))

    def plan(self, paid=None):
        launched = self.guess is None or paid is not None
        self.shot = not launched
        self.flight = fly(self.play.ball, self.play.blocks, trace=True)
        self.age, self.paid = 0, None
        if not launched:
            paid = pay(self.flight.broken)
        if self.flight.spot is None:
            self.target, self.paid = None, paid
            return
        with torch.no_grad():
            seen = torch.from_numpy(look(self.flight.blocks, self.flight.spot))
            self.values = self.network(seen).tolist()
        best = max(self.values)
        if paid is not None and self.guess is not None:
            self.lookahead = paid, best, self.guess
        self.angle, self.guess = self.values.index(best), best
        self.target = stand(self.flight.spot, self.angle)
