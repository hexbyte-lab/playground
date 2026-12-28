import random

from game.paddle import SPEED, WIDTH
from game.world import Blockbuster
from learning.checkpoint.progress import Progress
from learning.dataset.tries import Tries
from learning.exploration.explore import Explorer
from learning.policy.aim import Aim
from learning.regression.study import Student
from learning.reward.points import pay

HALF = 200
SURE = 0.01


class Learner:
    def __init__(self, checkpoint):
        self.checkpoint, self.new_record = checkpoint, False
        self.world = Blockbuster()
        self.explorer, self.tries = Explorer(), Tries()
        self.student, self.aim, self.progress = Student(), Aim(), Progress()
        self.new_game()

    @property
    def play(self):
        return self.world.play

    @property
    def explore(self):
        chance = 0.5 ** (self.tries.count / HALF)
        return chance if chance > SURE else 0

    def new_game(self):
        self.world.reset()
        self.progress.new_game()
        self.falling, self.wander = [], random.random() < self.explore
        self.guesses, self.part, self.place = None, None, None
        self.shot, self.blocks, self.move = None, 0, 0

    def choose(self):
        if self.wander:
            return self.explorer.choose(self.play)
        if not self.play.flying or self.play.ball.down <= 0:
            return self.go_to(WIDTH / 2)
        self.guesses = self.student.guess(self.play)
        landing = self.student.landing(self.guesses)
        place = self.aim.place(landing, self.play.blocks)
        if place != self.place:
            self.place, self.part = place, self.aim.choose(place)
        return self.go_to(landing - self.aim.offset(self.part))

    def go_to(self, x):
        away = x - self.play.paddle.x
        return 0 if abs(away) <= SPEED / 2 else 1 if away > 0 else -1

    def step(self):
        level = self.play.level
        self.move = self.choose()
        clues, points, _, _, news = self.world.step(self.move + 1)
        self.blocks += news["blocks"]
        if points:
            self.finish_try(points)
        elif self.play.level > level:
            self.progress.cleared()
            self.score_shot()
            self.start_try()
        elif self.play.ball.down <= 0:
            self.falling = []
        elif self.play.ball.area.bottom <= self.play.paddle.area.top:
            self.falling.append(clues)
        return points

    def finish_try(self, points):
        bounced = points > 0
        measured = self.progress.tried(bounced)
        if self.falling and self.tries.add(self.falling, points):
            self.student.read(self.tries.table)
        if measured:
            self.compare_with_best()
        self.student.study()
        self.score_shot()
        if bounced:
            ball = self.play.ball
            self.shot = self.aim.place(ball.x, self.play.blocks), self.aim.part(ball.touch)
        elif self.part is not None:
            self.aim.learn(self.place, self.part, points)
        self.start_try()

    def compare_with_best(self):
        if self.checkpoint.save_record(self.progress.caught[-1], self.student.network, self.aim):
            self.progress.mark_record()
            self.new_record = True
        elif self.progress.slipped(self.checkpoint.caught):
            saved = self.checkpoint.load()
            self.student.go_back(saved["network"])
            self.aim.pay = saved["aim"].numpy().copy()
            self.progress.mark_return()

    def score_shot(self):
        if self.shot:
            self.aim.learn(*self.shot, pay(self.blocks))
        self.shot, self.blocks = None, 0

    def start_try(self):
        self.falling, self.place, self.part = [], None, None
        self.wander = random.random() < self.explore
