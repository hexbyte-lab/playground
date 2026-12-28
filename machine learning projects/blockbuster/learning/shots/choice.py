import numpy as np

from game.ball import WIDEST_ANGLE
from game.paddle import SPEED, WIDE

ANGLES = 20
TOUCHES = np.linspace(-1, 1, ANGLES)
DIRECTIONS = TOUCHES * WIDEST_ANGLE


def stand(spot, angle):
    return spot - TOUCHES[angle] * WIDE / 2


def glide(paddle, target, frames=1):
    reach = SPEED * frames
    paddle.place(paddle.x + max(-reach, min(reach, target - paddle.x)))
