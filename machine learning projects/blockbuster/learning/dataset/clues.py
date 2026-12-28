import numpy as np

from game.paddle import HEIGHT, WIDTH

FEATURES = ["ball_x", "ball_y", "ball_across", "ball_down", "paddle_x"]


def read_clues(play):
    ball = play.ball
    clues = [
        ball.x / WIDTH, ball.y / HEIGHT,
        (ball.across + 1) / 2, (ball.down + 1) / 2,
        play.paddle.x / WIDTH,
    ]
    return np.clip(np.array(clues, np.float32), 0, 1)
