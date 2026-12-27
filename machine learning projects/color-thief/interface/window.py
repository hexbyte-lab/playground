import math
import time
import tkinter as tk
from collections import Counter
from tkinter import filedialog

from PIL import Image, ImageTk

from clustering.groups import GROUPS, drop_dots, join_groups
from features.columns import FEATURES, get_column, make_features
from interface.cube import ColorCube
from interface.theme import (
    ACCENT, ACCENT_HOVER, ART, AXES, BG, BOARD, BORDER, CARD, CARD_SIZE, FOOTER, GAP,
    HEADER, MARGIN, MUTED, PADDING, TEXT, TITLE,
    button_face, dot_sprite, fit_picture, group_badge, round_corners, rounded_box,
)
from sampling.pixels import SAMPLE_SIZE, load_picture, pick_pixels

FRAME_MS = 16
SLOW_PICKS = 15
SLOW_GAP = 0.3
FAST_SECONDS = 5.5
FLIGHT = 0.6
SPIN = 0.22
DOT_GAP = 0.3
FALL = 0.55
JOIN_SECONDS = 2.5
LINK_GROW = 0.4
WIDTH = 2 * MARGIN + 3 * CARD_SIZE[0] + 2 * GAP
HEIGHT = HEADER + CARD_SIZE[1] + MARGIN
FILETYPES = [("Pictures", "*.jpg *.jpeg *.png *.webp *.bmp")]


def release_time(place, total):
    if place < SLOW_PICKS:
        return place * SLOW_GAP
    rest = max(1, total - SLOW_PICKS)
    return SLOW_PICKS * SLOW_GAP + (place - SLOW_PICKS) * FAST_SECONDS / rest


class App:
    def __init__(self, root, path=None):
        self.root = root
        self.picture = None
        self.spots = []
        self.points = []
        self.landed = []
        self.flying = {}
        self.released = 0
        self.started = 0
        self.dots = []
        self.groups = []
        self.order = []
        self.dropped = 0
        self.shown_joined = None
        self.last_frame = time.monotonic()
        self.dragging = None
        self.cube = ColorCube()
        self.kept = []

        root.title("Color Thief")
        root.configure(bg=BG)
        root.resizable(False, False)
        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg=BG, highlightthickness=0)
        self.canvas.pack()
        self.canvas.create_text(
            MARGIN, HEADER / 2, text="Color Thief", fill=TEXT, font=("Segoe UI Semibold", 26), anchor="w"
        )
        self.build_cards()
        self.build_buttons()
        root.bind("<Key-o>", lambda event: self.open_picture())
        root.bind("<Key-O>", lambda event: self.open_picture())
        root.bind("<Key-d>", lambda event: self.drop_again())
        root.bind("<Key-D>", lambda event: self.drop_again())
        root.bind("<space>", lambda event: self.pick_again())
        if path:
            self.use_picture(path)
        self.animate()

    def keep(self, picture):
        photo = ImageTk.PhotoImage(picture)
        self.kept.append(photo)
        return photo

    def card_left(self, place):
        return MARGIN + place * (CARD_SIZE[0] + GAP)

    def build_cards(self):
        face = self.keep(rounded_box(CARD_SIZE, 20, CARD, BG, BORDER))
        self.titles = []
        self.art = []
        for place, title in enumerate(("Picture", "Random pixels", "Features")):
            left = self.card_left(place)
            self.canvas.create_image(left, HEADER, image=face, anchor="nw")
            self.titles.append(self.canvas.create_text(
                left + PADDING, HEADER + TITLE / 2 + 2, text=title, fill=TEXT,
                font=("Segoe UI Semibold", 14), anchor="w",
            ))
            self.art.append(self.canvas.create_image(
                left + CARD_SIZE[0] / 2, HEADER + TITLE + ART[1] / 2,
            ))
        self.picture_photo = None
        self.board_photo = None
        self.cube_photo = ImageTk.PhotoImage(self.cube.frame([]))
        self.canvas.itemconfigure(self.art[2], image=self.cube_photo)
        self.canvas.tag_bind(self.art[2], "<Button-1>", self.start_drag)
        self.canvas.tag_bind(self.art[2], "<B1-Motion>", self.drag)
        self.canvas.tag_bind(self.art[2], "<ButtonRelease-1>", self.stop_drag)
        self.canvas.tag_bind(self.art[2], "<Enter>", lambda event: self.canvas.configure(cursor="fleur"))
        self.canvas.tag_bind(self.art[2], "<Leave>", lambda event: self.canvas.configure(cursor=""))
        self.message = self.canvas.create_text(
            self.card_left(0) + CARD_SIZE[0] / 2, HEADER + CARD_SIZE[1] / 2,
            text="Open a picture to start", fill=MUTED, font=("Segoe UI", 13), width=ART[0], justify="center",
        )
        self.build_readout()
        self.build_groups()

    def build_readout(self):
        left = self.card_left(2) + PADDING
        middle = HEADER + CARD_SIZE[1] - FOOTER / 2 - 2
        self.swatch = self.canvas.create_image(left + 14, middle)
        self.swatch_photo = None
        self.numbers = {}
        for place, name in enumerate(FEATURES):
            x = left + 84 + place * 112
            self.canvas.create_text(
                x, middle, text=name, fill=AXES[name], font=("Segoe UI Semibold", 11), anchor="e", tags="readout"
            )
            self.numbers[name] = self.canvas.create_text(
                x + 8, middle, fill=TEXT, font=("Segoe UI Semibold", 15), anchor="w", tags="readout"
            )
        self.canvas.itemconfigure("readout", state="hidden")

    def build_groups(self):
        left = self.card_left(2) + PADDING
        middle = HEADER + CARD_SIZE[1] - FOOTER / 2 - 2
        self.badges = []
        self.counts = []
        for place in range(GROUPS):
            x = left + 14 + place * 80
            self.badges.append(self.canvas.create_image(x, middle, tags="groups"))
            self.counts.append(self.canvas.create_text(
                x + 21, middle, fill=TEXT, font=("Segoe UI Semibold", 13), anchor="w", tags="groups",
            ))
        self.badge_photos = []
        self.canvas.itemconfigure("groups", state="hidden")

    def build_buttons(self):
        right = self.add_button(
            WIDTH - MARGIN, "Open picture", self.open_picture, (ACCENT, BG), (ACCENT_HOVER, BG)
        )
        right = self.add_button(
            right - 12, "Pick again", self.pick_again, (CARD, TEXT, BORDER), (BOARD, TEXT, MUTED), "again"
        )
        self.add_button(
            right - 12, "Drop again", self.drop_again, (CARD, TEXT, BORDER), (BOARD, TEXT, MUTED), "drop"
        )
        self.canvas.itemconfigure("again", state="hidden")
        self.canvas.itemconfigure("drop", state="hidden")

    def add_button(self, right, text, action, plain, hover, tag="button"):
        faces = [self.keep(button_face(text, *style)) for style in (plain, hover)]
        item = self.canvas.create_image(right, HEADER / 2, image=faces[0], anchor="e", tags=tag)

        def change(face, cursor):
            self.canvas.itemconfigure(item, image=face)
            self.canvas.configure(cursor=cursor)

        self.canvas.tag_bind(item, "<Enter>", lambda event: change(faces[1], "hand2"))
        self.canvas.tag_bind(item, "<Leave>", lambda event: change(faces[0], ""))
        self.canvas.tag_bind(item, "<Button-1>", lambda event: action())
        return right - faces[0].width()

    def open_picture(self):
        path = filedialog.askopenfilename(parent=self.root, title="Pick a picture", filetypes=FILETYPES)
        if path:
            self.use_picture(path)

    def use_picture(self, path):
        try:
            picture = load_picture(path)
        except (OSError, ValueError, Image.DecompressionBombError):
            self.clear()
            self.canvas.itemconfigure(self.message, text="That picture can't be opened", state="normal")
            return
        self.picture = picture
        small = fit_picture(picture)
        self.small_size = small.size
        self.picture_photo = ImageTk.PhotoImage(round_corners(small, CARD))
        self.canvas.itemconfigure(self.art[0], image=self.picture_photo)
        self.canvas.itemconfigure(self.message, state="hidden")
        self.canvas.itemconfigure("again", state="normal")
        self.pick_again()

    def clear(self):
        self.picture = None
        self.reset()
        for item in self.art[:2]:
            self.canvas.itemconfigure(item, image="")
        self.canvas.itemconfigure(self.titles[1], text="Random pixels")
        self.canvas.itemconfigure("again", state="hidden")

    def reset(self):
        for item, _ in self.flying.values():
            self.canvas.delete(item)
        self.flying = {}
        self.spots = []
        self.points = []
        self.landed = []
        self.released = 0
        self.dots = []
        self.groups = []
        self.canvas.itemconfigure("readout", state="hidden")
        self.canvas.itemconfigure("groups", state="hidden")
        self.canvas.itemconfigure("drop", state="hidden")
        self.canvas.itemconfigure(self.titles[2], text="Features")
        self.canvas.itemconfigure(self.swatch, image="")

    def pick_again(self):
        if not self.picture:
            return
        self.reset()
        self.spots, colors = pick_pixels(self.picture, SAMPLE_SIZE)
        self.rows = make_features(colors)
        self.points = list(zip(*(get_column(self.rows, name) for name in FEATURES)))
        self.board = rounded_box(self.small_size, 12, BOARD, CARD)
        self.board_photo = ImageTk.PhotoImage(self.board)
        self.canvas.itemconfigure(self.art[1], image=self.board_photo)
        self.canvas.itemconfigure(self.titles[1], text="0 random pixels")
        self.started = time.monotonic()

    def drop_again(self):
        if not self.points or len(self.landed) < len(self.points):
            return
        self.dots = drop_dots()
        self.groups = join_groups(self.points, self.dots)
        self.order = sorted(
            range(len(self.points)),
            key=lambda place: math.dist(self.points[place], self.dots[self.groups[place]]),
        )
        self.dropped = time.monotonic()
        self.shown_joined = None
        self.badge_photos = [
            ImageTk.PhotoImage(group_badge(color, number)) for number, color in enumerate(self.dots)
        ]
        for badge, photo in zip(self.badges, self.badge_photos):
            self.canvas.itemconfigure(badge, image=photo)
        self.canvas.itemconfigure("readout", state="hidden")
        self.canvas.itemconfigure(self.swatch, image="")
        self.canvas.itemconfigure("groups", state="normal")
        self.canvas.itemconfigure("drop", state="normal")
        self.canvas.itemconfigure(self.titles[2], text=f"{GROUPS} groups")

    def cluster_frame(self, now):
        since = now - self.dropped
        dots = []
        for number, color in enumerate(self.dots):
            fall = (since - number * DOT_GAP) / FALL
            if fall > 0:
                dots.append((color, 1 - (1 - min(1, fall)) ** 3))
        joining = since - (GROUPS - 1) * DOT_GAP - FALL
        links = []
        if joining > 0 and self.dots:
            joined = min(len(self.order), math.ceil(joining / JOIN_SECONDS * len(self.order)))
            for turn, place in enumerate(self.order[:joined]):
                age = joining - turn * JOIN_SECONDS / len(self.order)
                links.append((self.points[place], self.groups[place], min(1, age / LINK_GROW)))
        if self.dots and len(links) != self.shown_joined:
            self.shown_joined = len(links)
            sizes = Counter(group for _, group, _ in links)
            for number, item in enumerate(self.counts):
                self.canvas.itemconfigure(item, text=sizes[number])
        return dots, links

    def small_spot(self, place):
        x, y = self.spots[place]
        return (
            (x + 0.5) * self.small_size[0] / self.picture.width,
            (y + 0.5) * self.small_size[1] / self.picture.height,
        )

    def stage_spot(self, card, place):
        x, y = self.small_spot(place)
        return (
            self.card_left(card) + CARD_SIZE[0] / 2 - self.small_size[0] / 2 + x,
            HEADER + TITLE + ART[1] / 2 - self.small_size[1] / 2 + y,
        )

    def release(self, now):
        total = len(self.spots)
        while self.released < total and release_time(self.released, total) <= now - self.started:
            photo = ImageTk.PhotoImage(dot_sprite(self.points[self.released], 7, 2))
            item = self.canvas.create_image(*self.stage_spot(0, self.released), image=photo)
            self.flying[self.released] = (item, photo)
            self.released += 1

    def fly(self, now):
        arrived = []
        for place, (item, _) in self.flying.items():
            progress = (now - self.started - release_time(place, len(self.spots))) / FLIGHT
            if progress >= 1:
                arrived.append(place)
                continue
            eased = progress * progress * (3 - 2 * progress)
            start = self.stage_spot(0, place)
            end = self.stage_spot(1, place)
            lift = 46 * math.sin(math.pi * eased)
            self.canvas.coords(item, start[0] + (end[0] - start[0]) * eased, start[1] - lift)
        for place in arrived:
            self.land(place, now)
        if arrived:
            self.board_photo.paste(self.board)
            self.canvas.itemconfigure(self.titles[1], text=f"{len(self.landed)} random pixels")
            self.show_numbers(arrived[-1])

    def land(self, place, now):
        self.canvas.delete(self.flying.pop(place)[0])
        dot = dot_sprite(self.points[place], 4, 1)
        x, y = self.small_spot(place)
        self.board.paste(dot, (round(x - dot.width / 2), round(y - dot.height / 2)), dot)
        self.landed.append((self.points[place], now))

    def show_numbers(self, place):
        self.swatch_photo = ImageTk.PhotoImage(dot_sprite(self.points[place], 11, 1))
        self.canvas.itemconfigure(self.swatch, image=self.swatch_photo)
        for name, item in self.numbers.items():
            self.canvas.itemconfigure(item, text=self.rows[place][name])
        self.canvas.itemconfigure("readout", state="normal")

    def start_drag(self, event):
        self.dragging = (event.x, event.y)

    def drag(self, event):
        if self.dragging:
            self.cube.rotate((event.x - self.dragging[0]) * 0.01, (event.y - self.dragging[1]) * 0.01)
            self.dragging = (event.x, event.y)

    def stop_drag(self, event):
        self.dragging = None

    def animate(self):
        now = time.monotonic()
        if not self.dragging:
            self.cube.rotate(SPIN * min(0.1, now - self.last_frame), 0)
        self.last_frame = now
        self.release(now)
        self.fly(now)
        if self.points and not self.dots and len(self.landed) == len(self.points):
            if now - self.landed[-1][1] > FLIGHT:
                self.drop_again()
        dots, links = self.cluster_frame(now)
        self.cube_photo.paste(self.cube.frame([(color, now - born) for color, born in self.landed], dots, links))
        self.root.after(FRAME_MS, self.animate)
