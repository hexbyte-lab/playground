from sky.towers import HEIGHT, TOWER_WIDTH, SPEED

BIRD_X = 190
RADIUS = 15
GRAVITY = 0.5
FLAP = -8


class Bird:
    def __init__(self):
        self.x = BIRD_X
        self.y = HEIGHT / 2
        self.fall = 0
        self.alive = True
        self.passed = 0
        self.far = 0
        self.since_flap = 99

    def move(self, flap):
        self.since_flap += 1
        if flap:
            self.fall = FLAP
            self.since_flap = 0
        self.fall += GRAVITY
        self.y += self.fall

    def drift(self):
        self.x -= SPEED

    def drop(self):
        if self.y < HEIGHT - RADIUS:
            self.move(False)
            self.y = min(self.y, HEIGHT - RADIUS)

    def check(self, towers):
        outside = self.y < RADIUS or self.y > HEIGHT - RADIUS
        if outside or any(tower.hits(self.x, self.y, RADIUS) for tower in towers):
            self.alive = False
            self.fall = min(self.fall, 0)
            return
        self.far += SPEED
        for tower in towers:
            edge = tower.x + TOWER_WIDTH
            if edge < self.x <= edge + SPEED:
                self.passed += 1
