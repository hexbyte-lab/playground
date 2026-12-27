import math
import random

from interface.theme import dot_face

LIFE = 36
EACH = 7


class Feathers:
    def __init__(self):
        self.bits = []

    def burst(self, x, y, color):
        for _ in range(EACH):
            way, pace = random.uniform(0, 2 * math.pi), random.uniform(1, 4)
            self.bits.append([x, y, math.cos(way) * pace, math.sin(way) * pace, 0, color])

    def clear(self):
        self.bits = []

    def draw(self, view):
        for bit in self.bits:
            bit[0] += bit[2]
            bit[1] += bit[3]
            bit[2] *= 0.94
            bit[3] = bit[3] * 0.94 + 0.08
            bit[4] += 1
            face = dot_face(bit[5], 4 if bit[4] < LIFE / 2 else 3)
            face.set_alpha(round(255 * max(0, 1 - bit[4] / LIFE)))
            view.blit(face, face.get_rect(center=bit[:2]))
            face.set_alpha(255)
        self.bits = [bit for bit in self.bits if bit[4] < LIFE]
