import math
import time

import pygame

from agent.mouse import START, Mouse
from curve.history import History
from exploration.choose import EXPLORE
from interface.behind import BehindScenes
from interface.chart import CurveChart
from interface.theme import (
    ACCENT, ACCENT_HOVER, BAD, BEST, BG, BOLD, BORDER, CARD, CELL, FLOOR, FONT, FOOTER,
    GAP, GOOD, HEADER, MARGIN, MUTED, PADDING, PANEL, RANDOM, TEXT,
    arrow_face, block_face, bubble_face, bubble_width, button_face, dot_face, draw_cat, draw_cheese, draw_maze, draw_mouse,
    rounded_box, way_face,
)
from learning.scores import WAYS
from maze.grid import SIZE, step
from maze.places import build_world, find_path
from policy.best import best_way
from policy.route import count_steps, walk_policy
from reward.points import REWARDS, give_points, round_over

FPS = 60
WALK = 0.16
BUMP = 0.22
TRAIL = 14
POPUP = 0.8
ROUND_END = 1.2
FAST_MOVES = 20
SHADES = 20
HEADINGS = {"up": 0, "left": 90, "down": 180, "right": 270}
KEYS = {pygame.K_UP: "up", pygame.K_DOWN: "down", pygame.K_LEFT: "left", pygame.K_RIGHT: "right"}
SIDE = SIZE * CELL + 2 * PADDING
HINTS = 104
BEHIND = 212
CURVE = SIDE - HINTS - BEHIND - 2 * GAP
NO_PATHS = "No paths to the cheese"
FLASH = 0.5
WINDOW = (SIDE + GAP + PANEL + 2 * MARGIN, HEADER + SIDE + FOOTER)


class App:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Maze Mouse")
        self.art = draw_mouse()
        self.cheese_art = draw_cheese()
        self.cat_art = draw_cat()
        pygame.display.set_icon(self.art)
        self.screen = pygame.display.set_mode(WINDOW)
        self.clock = pygame.time.Clock()
        self.title = pygame.font.Font(BOLD, 36).render("Maze Mouse", True, TEXT)
        self.font = pygame.font.Font(FONT, 19)
        self.small = pygame.font.Font(BOLD, 18)
        self.large = pygame.font.Font(BOLD, 34)
        self.open = True
        self.running = False
        self.hovering = False
        self.fast = False
        self.policy = False
        self.dragging = None
        self.flash = None
        self.dots = {
            explored: [dot_face(color, 6, (age + 1) / TRAIL) for age in range(TRAIL)]
            for explored, color in ((False, BEST), (True, RANDOM))
        }
        self.ways = {
            (action, good, shade): way_face(action, GOOD if good else BAD, 0.12 + 0.88 * shade / SHADES)
            for action in WAYS for good in (True, False) for shade in range(1, SHADES + 1)
        }
        self.arrows = {(action, sure): arrow_face(action, 1 if sure else 0.35) for action in WAYS for sure in (True, False)}
        self.build_buttons()
        self.build_panel()
        self.new_maze()

    def build_buttons(self):
        solid = ((ACCENT, BG), (ACCENT_HOVER, BG))
        soft = ((CARD, TEXT, BORDER), (FLOOR[0], TEXT, BORDER))
        self.faces = {
            name: [button_face(name, *style) for style in styles]
            for name, styles in (
                ("Start", solid), ("Pause", solid), ("Fast", soft), ("Slow", soft), ("Policy", soft),
                ("Explore", soft), ("New maze", soft),
            )
        }

    def build_panel(self):
        self.panel_left = MARGIN + SIDE + GAP
        self.curve_card = rounded_box((PANEL, CURVE), 20, CARD, BORDER)
        self.behind_card = rounded_box((PANEL, BEHIND), 20, CARD, BORDER)
        self.hint_card = rounded_box((PANEL, HINTS), 20, CARD, BORDER)
        heading = pygame.font.Font(BOLD, 20)
        self.curve_card.blit(heading.render("Learning curve", True, TEXT), (22, 16))
        self.behind = BehindScenes(PANEL - 44)
        block = block_face(30)
        cheese = pygame.transform.smoothscale(self.cheese_art, (34, 34))
        for art, text, y in ((cheese, "Drag the cheese", 32), (block, "Tap a square for a wall", 74)):
            self.hint_card.blit(art, art.get_rect(center=(44, y)))
            label = self.font.render(text, True, TEXT)
            self.hint_card.blit(label, label.get_rect(midleft=(80, y)))
        self.found_face = button_face("Found!", GOOD, BG)
        self.chart = CurveChart((PANEL - 24, CURVE - 58))

    def buttons(self):
        right = WINDOW[0] - MARGIN
        for name, widest, action in (
            ("Pause" if self.running else "Start", "Pause", self.toggle),
            ("Slow" if self.fast else "Fast", "Slow", self.change_speed),
            ("Explore" if self.policy else "Policy", "Explore", self.change_policy),
            ("New maze", "New maze", self.new_maze),
        ):
            yield name, self.faces[name][0].get_rect(midright=(right, HEADER / 2)), action
            right -= self.faces[widest][0].get_width() + 12

    def new_maze(self):
        self.maze, self.cheese, self.cat = build_world(START)
        self.mouse = Mouse(self.maze)
        self.board = draw_maze(self.maze)
        self.tries = {False: 0, True: 0}
        self.round = 1
        self.history = History()
        self.behind.forget()
        self.celebrated = False
        self.dragging = None
        self.flash = None
        self.popups = []
        self.start_round()

    def start_round(self):
        self.mouse.go_home()
        self.trail = []
        self.walk = None
        self.waiting = None
        self.ended = None
        self.place = self.mouse.cell
        self.check_paths()
        self.angle = HEADINGS["down" if self.maze.can_move(self.mouse.cell, "down") else "right"]

    def toggle(self):
        self.running = not self.running
        self.waiting = None

    def change_speed(self):
        self.fast = not self.fast
        if self.fast:
            self.running = True

    def change_policy(self):
        self.policy = not self.policy

    def choose(self):
        return self.mouse.choose(0 if self.policy else EXPLORE)

    def cell_at(self, spot):
        column = (spot[0] - MARGIN - PADDING) // CELL
        row = (spot[1] - HEADER - PADDING) // CELL
        return (row, column) if self.maze.inside((row, column)) else None

    def check_paths(self):
        starts = {START, self.mouse.cell} - {self.cat}
        self.stuck = not all(find_path(self.maze, start, self.cheese, avoid=self.cat) for start in starts)
        if self.stuck:
            self.bubble = self.make_bubble()
        self.check_found()

    def check_found(self):
        self.shortest = count_steps(find_path(self.maze, START, self.cheese, avoid=self.cat))
        self.route = count_steps(walk_policy(self.mouse.scores, self.maze, START, self.cheese, self.cat))
        self.found = self.route is not None and self.route == self.shortest
        if self.found and not self.celebrated:
            self.celebrated = True
            self.history.mark("found")

    def make_bubble(self):
        x, y = self.middle(self.cat)
        width = bubble_width(NO_PATHS)
        left = max(MARGIN + 8, min(MARGIN + SIDE - 8 - width, x - width / 2))
        below = self.cat[0] == 0
        face = bubble_face(NO_PATHS, x - left, below)
        return face, (left, y + 28 if below else y - 28 - face.get_height())

    def refuse(self, cell):
        self.flash = (cell, time.monotonic())

    def press(self, spot):
        cell = self.cell_at(spot)
        if cell == self.cheese:
            self.dragging = spot
        elif cell:
            self.tap(cell)

    def tap(self, cell):
        if cell in self.maze.blocks:
            self.maze.blocks.remove(cell)
        else:
            if cell in (START, self.cat, self.mouse.cell):
                self.refuse(cell)
                return
            self.maze.blocks.add(cell)
        self.history.mark("wall")
        self.celebrated = False
        self.check_paths()
        self.board = draw_maze(self.maze)

    def drop_cheese(self, spot):
        self.dragging = None
        cell = self.cell_at(spot)
        if not cell or cell == self.cheese:
            return
        if cell in {START, self.cat, self.mouse.cell} | self.maze.blocks:
            self.refuse(cell)
            return
        self.cheese = cell
        self.history.mark("cheese")
        self.celebrated = False
        self.check_paths()

    def handle(self, event):
        if event.type == pygame.QUIT:
            self.open = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                self.toggle()
            elif event.key == pygame.K_f:
                self.change_speed()
            elif event.key == pygame.K_p:
                self.change_policy()
            elif event.key == pygame.K_n:
                self.new_maze()
            elif event.key in KEYS and not self.running:
                self.go(KEYS[event.key])
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for _, area, action in list(self.buttons()):
                if area.collidepoint(event.pos):
                    action()
                    return
            self.press(event.pos)
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            self.dragging = event.pos
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.dragging:
            self.drop_cheese(event.pos)

    def go(self, action, choice="you"):
        if self.ended:
            return
        if self.walk:
            self.waiting = action
            return
        start = self.mouse.cell
        moved = self.mouse.move(action)
        turn = (HEADINGS[action] - self.angle + 180) % 360 - 180
        self.walk = {
            "action": action, "choice": choice, "start": start, "end": step(start, action), "moved": moved,
            "angle": self.angle, "turn": turn, "began": time.monotonic(),
        }

    def explore(self):
        action, explored = self.choose()
        self.tries[explored] += 1
        self.trail = (self.trail + [(self.mouse.cell, explored)])[-TRAIL:]
        self.go(action, "random" if explored else "best")

    def run_fast(self):
        for _ in range(FAST_MOVES):
            before = self.mouse.cell
            action, explored = self.choose()
            self.tries[explored] += 1
            self.trail = (self.trail + [(before, explored)])[-TRAIL:]
            self.mouse.move(action)
            self.angle = HEADINGS[action]
            points, over = self.learn(before, action, "random" if explored else "best")
            if over:
                self.popups = [(points, self.mouse.cell, time.monotonic())]
                self.round += 1
                self.start_round()
        self.place = self.mouse.cell

    def learn(self, before, action, choice):
        points = give_points(self.mouse.cell, self.cheese, self.cat)
        over = round_over(self.mouse.cell, self.cheese, self.cat)
        push = self.mouse.feel(before, action, points, over)
        self.behind.record(choice, push)
        if over:
            self.history.add_round(self.mouse.points)
        return points, over

    def reward(self, before, action, choice):
        points, over = self.learn(before, action, choice)
        self.popups.append((points, self.mouse.cell, time.monotonic()))
        if over:
            self.ended = time.monotonic()
            self.waiting = None

    def update(self):
        if self.ended:
            if time.monotonic() - self.ended > ROUND_END:
                self.round += 1
                self.start_round()
            return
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
            self.reward(walk["start"], walk["action"], walk["choice"])
        if self.ended:
            return
        if self.waiting:
            action, self.waiting = self.waiting, None
            self.go(action)
        elif self.running and self.fast:
            self.run_fast()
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
        if self.found:
            left = MARGIN + self.title.get_width() + 20
            self.screen.blit(self.found_face, self.found_face.get_rect(midleft=(left, HEADER / 2)))
        pointer = pygame.mouse.get_pos()
        hovering = False
        for name, area, _ in self.buttons():
            hover = area.collidepoint(pointer)
            hovering = hovering or hover
            self.screen.blit(self.faces[name][hover], area)
        hovering = bool(hovering or self.dragging or self.cell_at(pointer))
        if hovering != self.hovering:
            self.hovering = hovering
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND if hovering else pygame.SYSTEM_CURSOR_ARROW)
        self.screen.blit(self.board, (MARGIN, HEADER))
        self.draw_panel()
        self.draw_flash()
        if self.policy:
            self.draw_policy()
        else:
            self.draw_scores()
        for age, (cell, explored) in enumerate(self.trail, TRAIL - len(self.trail)):
            dot = self.dots[explored][age]
            self.screen.blit(dot, dot.get_rect(center=self.middle(cell)))
        self.screen.blit(self.cat_art, self.cat_art.get_rect(center=self.middle(self.cat)))
        cheese_spot = self.dragging or self.middle(self.cheese)
        self.screen.blit(self.cheese_art, self.cheese_art.get_rect(center=cheese_spot))
        mouse = pygame.transform.rotozoom(self.art, self.angle, 0.5)
        if not (self.ended and self.mouse.cell == self.cat):
            self.screen.blit(mouse, mouse.get_rect(center=self.middle(self.place)))
        self.draw_popups()
        if self.stuck:
            self.screen.blit(*self.bubble)
        self.draw_counts()

    def draw_panel(self):
        self.screen.blit(self.curve_card, (self.panel_left, HEADER))
        top = HEADER + CURVE + GAP
        self.screen.blit(self.behind_card, (self.panel_left, top))
        self.behind.tick(self.fast)
        self.behind.draw(
            self.screen, self.panel_left + 22, top + 28,
            0 if self.policy else EXPLORE, self.route, self.shortest,
        )
        self.screen.blit(self.hint_card, (self.panel_left, HEADER + SIDE - HINTS))
        self.screen.blit(self.chart.draw(self.history), (self.panel_left + 8, HEADER + 50))
        if self.history.curve:
            label = self.font.render(f"{self.history.curve[-1]:+.0f}", True, TEXT)
            self.screen.blit(label, label.get_rect(topright=(self.panel_left + PANEL - 22, HEADER + 17)))

    def draw_flash(self):
        if not self.flash:
            return
        cell, born = self.flash
        age = (time.monotonic() - born) / FLASH
        if age >= 1:
            self.flash = None
            return
        tile = pygame.Surface((CELL, CELL))
        tile.fill(BAD)
        tile.set_alpha(round(170 * (1 - age)))
        x, y = self.middle(cell)
        self.screen.blit(tile, (x - CELL / 2, y - CELL / 2))

    def draw_policy(self):
        for row, column in zip(*self.mouse.scores.any(axis=2).nonzero()):
            cell = (int(row), int(column))
            action = best_way(self.mouse.scores, cell)
            if cell in {self.cheese, self.cat} | self.maze.blocks or not self.maze.can_move(cell, action):
                continue
            face = self.arrows[action, bool(self.mouse.scores[cell].max() > 0)]
            self.screen.blit(face, face.get_rect(center=self.middle(cell)))

    def draw_scores(self):
        for row, column, way in zip(*self.mouse.scores.nonzero()):
            cell, action = (int(row), int(column)), WAYS[way]
            if cell not in self.maze.blocks and self.maze.can_move(cell, action):
                score = self.mouse.scores[cell][way]
                shade = max(1, round(min(1, abs(score) / REWARDS["cheese"]) ** 0.6 * SHADES))
                x, y = self.middle(cell)
                self.screen.blit(self.ways[action, bool(score > 0), shade], (x - CELL / 2, y - CELL / 2))

    def draw_popups(self):
        now = time.monotonic()
        self.popups = [popup for popup in self.popups if now - popup[2] < self.popup_life(popup[0])]
        for points, cell, born in self.popups:
            age = (now - born) / self.popup_life(points)
            font, color = (self.small, TEXT) if points == REWARDS["step"] else (self.large, GOOD if points > 0 else BAD)
            x, y = self.middle(cell)
            for ink, shift in (("#0e1116", 2), (color, 0)):
                text = font.render(f"{points:+d}", True, ink)
                text.set_alpha(round(255 * min(1, 2 - 2 * age)))
                spot = text.get_rect(center=(x + shift / 2, y - 26 - 18 * age + shift))
                self.screen.blit(text, spot.clamp(self.screen.get_rect()))

    def popup_life(self, points):
        return POPUP if points == REWARDS["step"] else ROUND_END

    def draw_counts(self):
        middle = HEADER + SIDE + FOOTER / 2
        for explored, name, x in ((False, "best", MARGIN), (True, "random", MARGIN + 165)):
            dot = self.dots[explored][-1]
            self.screen.blit(dot, dot.get_rect(midleft=(x, middle)))
            text = self.font.render(f"{name}  {self.tries[explored]:,}", True, TEXT)
            self.screen.blit(text, text.get_rect(midleft=(x + 22, middle)))
        points = self.font.render(f"points  {self.mouse.points:+d}" if self.mouse.points else "points  0", True, TEXT)
        self.screen.blit(points, points.get_rect(midright=(MARGIN + SIDE, middle)))
        count = self.font.render(f"round  {self.round}", True, MUTED)
        self.screen.blit(count, count.get_rect(midright=(MARGIN + SIDE - 130, middle)))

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
