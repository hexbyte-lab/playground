import math
import time

import pygame

from agent.mouse import Mouse
from interface.theme import (
    ACCENT, ACCENT_HOVER, BEST, BG, BOLD, BORDER, CARD, CELL, FLOOR, FONT, FOOTER,
    HEADER, MARGIN, PADDING, RANDOM, TEXT,
    button_face, dot_face, draw_maze, draw_mouse,
)
from maze.grid import SIZE, Maze, step

FPS = 60
WALK = 0.16
BUMP = 0.22
TRAIL = 14
HEADINGS = {"up": 0, "left": 90, "down": 180, "right": 270}
KEYS = {pygame.K_UP: "up", pygame.K_DOWN: "down", pygame.K_LEFT: "left", pygame.K_RIGHT: "right"}
SIDE = SIZE * CELL + 2 * PADDING
WINDOW = (SIDE + 2 * MARGIN, HEADER + SIDE + FOOTER)


class App:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Maze Mouse")
        self.art = draw_mouse()
        pygame.display.set_icon(self.art)
        self.screen = pygame.display.set_mode(WINDOW)
        self.clock = pygame.time.Clock()
        self.title = pygame.font.Font(BOLD, 36).render("Maze Mouse", True, TEXT)
        self.font = pygame.font.Font(FONT, 19)
        self.open = True
        self.running = False
        self.hovering = False
        self.dots = {
            explored: [dot_face(color, 6, (age + 1) / TRAIL) for age in range(TRAIL)]
            for explored, color in ((False, BEST), (True, RANDOM))
        }
        self.build_buttons()
        self.new_maze()

    def build_buttons(self):
        solid = ((ACCENT, BG), (ACCENT_HOVER, BG))
        soft = ((CARD, TEXT, BORDER), (FLOOR[0], TEXT, BORDER))
        self.faces = {
            name: [button_face(name, *style) for style in styles]
            for name, styles in (("Start", solid), ("Pause", solid), ("New maze", soft))
        }

    def buttons(self):
        right = WINDOW[0] - MARGIN
        for name, action in (("Pause" if self.running else "Start", self.toggle), ("New maze", self.new_maze)):
            yield name, self.faces[name][0].get_rect(midright=(right, HEADER / 2)), action
            right -= self.faces["Pause"][0].get_width() + 12

    def new_maze(self):
        self.maze = Maze()
        self.mouse = Mouse(self.maze)
        self.board = draw_maze(self.maze)
        self.tries = {False: 0, True: 0}
        self.trail = []
        self.walk = None
        self.waiting = None
        self.place = self.mouse.cell
        self.angle = HEADINGS["down" if self.maze.can_move(self.mouse.cell, "down") else "right"]

    def toggle(self):
        self.running = not self.running
        self.waiting = None

    def handle(self, event):
        if event.type == pygame.QUIT:
            self.open = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                self.toggle()
            elif event.key == pygame.K_n:
                self.new_maze()
            elif event.key in KEYS and not self.running:
                self.go(KEYS[event.key])
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for _, area, action in list(self.buttons()):
                if area.collidepoint(event.pos):
                    action()
                    break

    def go(self, action):
        if self.walk:
            self.waiting = action
            return
        start = self.mouse.cell
        moved = self.mouse.move(action)
        turn = (HEADINGS[action] - self.angle + 180) % 360 - 180
        self.walk = {
            "start": start, "end": step(start, action), "moved": moved,
            "angle": self.angle, "turn": turn, "began": time.monotonic(),
        }

    def explore(self):
        action, explored = self.mouse.choose()
        self.tries[explored] += 1
        self.trail = (self.trail + [(self.mouse.cell, explored)])[-TRAIL:]
        self.go(action)

    def update(self):
        if self.walk:
            walk = self.walk
            length = WALK if walk["moved"] else BUMP
            progress = min(1, (time.monotonic() - walk["began"]) / length)
            reach = progress if walk["moved"] else 0.1 * math.sin(math.pi * progress)
            self.place = tuple(a + (b - a) * reach for a, b in zip(walk["start"], walk["end"]))
            self.angle = (walk["angle"] + walk["turn"] * min(1, progress * 2)) % 360
            if progress < 1:
                return
            self.place = self.mouse.cell
            self.walk = None
        if self.waiting:
            action, self.waiting = self.waiting, None
            self.go(action)
        elif self.running:
            self.explore()

    def middle(self, place):
        return (
            MARGIN + PADDING + (place[1] + 0.5) * CELL,
            HEADER + PADDING + (place[0] + 0.5) * CELL,
        )

    def draw(self):
        self.screen.fill(BG)
        self.screen.blit(self.title, self.title.get_rect(midleft=(MARGIN, HEADER / 2)))
        pointer = pygame.mouse.get_pos()
        hovering = False
        for name, area, _ in self.buttons():
            hover = area.collidepoint(pointer)
            hovering = hovering or hover
            self.screen.blit(self.faces[name][hover], area)
        if hovering != self.hovering:
            self.hovering = hovering
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND if hovering else pygame.SYSTEM_CURSOR_ARROW)
        self.screen.blit(self.board, (MARGIN, HEADER))
        for age, (cell, explored) in enumerate(self.trail, TRAIL - len(self.trail)):
            dot = self.dots[explored][age]
            self.screen.blit(dot, dot.get_rect(center=self.middle(cell)))
        mouse = pygame.transform.rotozoom(self.art, self.angle, 0.5)
        self.screen.blit(mouse, mouse.get_rect(center=self.middle(self.place)))
        self.draw_counts()

    def draw_counts(self):
        middle = HEADER + SIDE + FOOTER / 2
        for explored, name, x in ((False, "best it knows", MARGIN), (True, "random try", MARGIN + 210)):
            dot = self.dots[explored][-1]
            self.screen.blit(dot, dot.get_rect(midleft=(x, middle)))
            text = self.font.render(f"{name}  {self.tries[explored]:,}", True, TEXT)
            self.screen.blit(text, text.get_rect(midleft=(x + 22, middle)))

    def frame(self):
        for event in pygame.event.get():
            self.handle(event)
        self.update()
        self.draw()
        pygame.display.flip()
        self.clock.tick(FPS)

    def run(self):
        while self.open:
            self.frame()
        pygame.quit()
