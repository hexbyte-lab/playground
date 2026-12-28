import pygame

WIDTH, HEIGHT = 880, 620
WIDE, TALL = 124, 16
SPEED = 11


class Paddle:
    def __init__(self):
        self.x = WIDTH / 2

    @property
    def area(self):
        return pygame.Rect(round(self.x - WIDE / 2), HEIGHT - 44, WIDE, TALL)

    def place(self, x):
        self.x = max(WIDE / 2, min(WIDTH - WIDE / 2, x))

    def slide(self, direction):
        self.place(self.x + direction * SPEED)
