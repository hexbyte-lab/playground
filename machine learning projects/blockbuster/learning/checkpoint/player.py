from learning.learner import Learner


class SavedPlayer(Learner):
    explore = 0

    def __init__(self, checkpoint):
        super().__init__(checkpoint)
        saved = checkpoint.load()
        self.student.network.load_state_dict(saved["network"])
        self.aim.pay = saved["aim"].numpy()
        self.aim.frozen = True

    def step(self):
        level = self.play.level
        self.move = self.choose()
        _, points, _, _, _ = self.world.step(self.move + 1)
        if points or self.play.level > level:
            self.start_try()
        return points
