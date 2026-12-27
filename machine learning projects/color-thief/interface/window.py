import math
import time
import tkinter as tk
from collections import Counter
from tkinter import filedialog

from PIL import Image, ImageTk

from clustering.groups import FEWEST, GROUPS, MOST, drop_dots
from features.columns import FEATURES, get_column, make_features
from interface.cube import ColorCube
from interface.theme import (
    ACCENT, ACCENT_HOVER, ART, AXES, BG, BOARD, BORDER, CARD, CARD_SIZE, CODES, FOOTER, GAP,
    HEADER, MARGIN, MUTED, PADDING, TEXT, TITLE,
    button_face, dot_sprite, fit_picture, group_badge, knob_face, loss_line, round_corners, rounded_box, swatch_face,
)
from kmeans.epochs import run_epochs
from quantization.codes import color_code
from quantization.paint import paint_row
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
SLOW_EPOCHS = 4
SLOW_EPOCH = 1.3
FAST_EPOCH = 0.5
GLIDE = 0.6
PAINT_SECONDS = 1.6
INSTANT = 1000
REPAINT_SECONDS = 0.5
PAINT_BUDGET = 0.02
CARDS = 4
CODES_PER_ROW = 4
COPIED_MS = 900
WIDTH = 2 * MARGIN + CARDS * CARD_SIZE[0] + (CARDS - 1) * GAP
HEIGHT = HEADER + CARD_SIZE[1] + MARGIN
FILETYPES = [("Pictures", "*.jpg *.jpeg *.png *.webp *.bmp")]


def release_time(place, total):
    if place < SLOW_PICKS:
        return place * SLOW_GAP
    rest = max(1, total - SLOW_PICKS)
    return SLOW_PICKS * SLOW_GAP + (place - SLOW_PICKS) * FAST_SECONDS / rest


def epoch_length(epoch):
    return SLOW_EPOCH if epoch <= SLOW_EPOCHS else FAST_EPOCH


def solid(color):
    return tuple(round(value) for value in color)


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
        self.history = []
        self.order = []
        self.shown_epoch = None
        self.count = GROUPS
        self.painted = None
        self.painting = None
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
        root.bind("<Left>", lambda event: self.set_count(self.count - 1))
        root.bind("<Right>", lambda event: self.set_count(self.count + 1))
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
        for place, title in enumerate(("Picture", "Random pixels", "Features", "Colors")):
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
        self.build_slider()
        self.build_codes()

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
        for place in range(MOST):
            self.badges.append(self.canvas.create_image(left, middle - 9, tags="groups"))
            self.counts.append(self.canvas.create_text(
                left, middle + 16, fill=TEXT, font=("Segoe UI Semibold", 11), tags="groups",
            ))
        self.badge_photos = []
        right = self.card_left(2) + CARD_SIZE[0] - PADDING
        title = HEADER + TITLE / 2 + 2
        self.loss_photo = None
        self.loss_art = self.canvas.create_image(right, title, anchor="e", tags="groups")
        self.loss_text = self.canvas.create_text(
            right - 98, title, fill=MUTED, font=("Segoe UI", 12), anchor="e", tags="groups"
        )
        self.canvas.itemconfigure("groups", state="hidden")

    def build_slider(self):
        self.track = (self.card_left(3) + PADDING + 34, self.card_left(3) + CARD_SIZE[0] - PADDING - 34)
        middle = HEADER + CARD_SIZE[1] - FOOTER / 2 - 2
        start, end = self.track
        for x, text in ((start - 28, FEWEST), (end + 28, MOST)):
            self.canvas.create_text(x, middle, text=text, fill=MUTED, font=("Segoe UI", 12), tags="slider")
        self.canvas.create_rectangle(
            start - 14, middle - 16, end + 14, middle + 16, fill=CARD, outline="", tags=("slider", "grip")
        )
        self.canvas.create_line(
            start, middle, end, middle, fill=BORDER, width=4, capstyle="round", tags=("slider", "grip")
        )
        self.fill = self.canvas.create_line(
            start, middle, start, middle, fill=ACCENT, width=4, capstyle="round", tags=("slider", "grip")
        )
        self.knob = self.canvas.create_image(
            start, middle, image=self.keep(knob_face(ACCENT)), tags=("slider", "grip")
        )
        self.canvas.tag_bind("grip", "<Button-1>", self.slide)
        self.canvas.tag_bind("grip", "<B1-Motion>", self.slide)
        self.canvas.tag_bind("grip", "<Enter>", lambda event: self.canvas.configure(cursor="hand2"))
        self.canvas.tag_bind("grip", "<Leave>", lambda event: self.canvas.configure(cursor=""))
        self.place_knob()
        self.canvas.itemconfigure("slider", state="hidden")

    def build_codes(self):
        left = self.card_left(3) + PADDING
        top = HEADER + CARD_SIZE[1] - FOOTER - CODES
        self.codes = []
        self.swatches = []
        self.swatch_photos = []
        for place in range(MOST):
            x = left + place % CODES_PER_ROW * ART[0] / CODES_PER_ROW
            y = top + 22 + place // CODES_PER_ROW * 30
            tag = f"code{place}"
            self.swatches.append(self.canvas.create_image(x, y, anchor="w", tags=tag))
            self.codes.append(self.canvas.create_text(
                x + 26, y, fill=TEXT, font=("Consolas", 11), anchor="w", tags=tag,
            ))
            self.canvas.tag_bind(tag, "<Button-1>", lambda event, place=place: self.copy_code(place))
            self.canvas.tag_bind(tag, "<Enter>", lambda event: self.canvas.configure(cursor="hand2"))
            self.canvas.tag_bind(tag, "<Leave>", lambda event: self.canvas.configure(cursor=""))
        self.palette = []

    def show_codes(self, palette):
        self.palette = palette
        for swatch in self.swatches:
            self.canvas.itemconfigure(swatch, image="")
        self.swatch_photos = [ImageTk.PhotoImage(swatch_face(color)) for color in palette]
        for swatch, photo in zip(self.swatches, self.swatch_photos):
            self.canvas.itemconfigure(swatch, image=photo)
        for place in range(MOST):
            self.show_code(place)

    def show_code(self, place):
        text = color_code(self.palette[place]) if place < len(self.palette) else ""
        self.canvas.itemconfigure(self.codes[place], text=text)

    def copy_code(self, place):
        if place >= len(self.palette):
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(color_code(self.palette[place]))
        self.canvas.itemconfigure(self.codes[place], text="Copied")
        self.root.after(COPIED_MS, self.show_code, place)

    def place_knob(self):
        start, end = self.track
        x = start + (self.count - FEWEST) / (MOST - FEWEST) * (end - start)
        middle = self.canvas.coords(self.knob)[1]
        self.canvas.coords(self.knob, x, middle)
        self.canvas.coords(self.fill, start, middle, x, middle)

    def slide(self, event):
        start, end = self.track
        self.set_count(round(FEWEST + (event.x - start) / (end - start) * (MOST - FEWEST)))

    def set_count(self, count):
        count = max(FEWEST, min(MOST, count))
        if count == self.count or not self.picture:
            return
        self.count = count
        self.place_knob()
        self.canvas.itemconfigure(self.titles[3], text=f"{count} colors")
        if self.dots:
            self.drop_again(instant=True)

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
        self.small = small
        self.small_size = small.size
        self.picture_photo = ImageTk.PhotoImage(round_corners(small, CARD))
        self.canvas.itemconfigure(self.art[0], image=self.picture_photo)
        self.canvas.itemconfigure(self.message, state="hidden")
        self.canvas.itemconfigure("again", state="normal")
        self.canvas.itemconfigure("slider", state="normal")
        self.canvas.itemconfigure(self.titles[3], text=f"{self.count} colors")
        self.pick_again()

    def clear(self):
        self.picture = None
        self.reset()
        for item in (self.art[0], self.art[1], self.art[3]):
            self.canvas.itemconfigure(item, image="")
        self.canvas.itemconfigure("slider", state="hidden")
        self.canvas.itemconfigure(self.titles[3], text="Colors")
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
        self.painting = None
        self.show_codes([])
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
        self.clear_painting()
        self.started = time.monotonic()

    def clear_painting(self):
        self.painting = None
        self.show_codes([])
        self.painted = Image.new("RGB", self.small_size, BOARD)
        self.painted_photo = ImageTk.PhotoImage(round_corners(self.painted, CARD))
        self.canvas.itemconfigure(self.art[3], image=self.painted_photo)

    def start_painting(self, now, seconds):
        palette = [solid(color) for color in self.history[-1][0]]
        self.show_codes(palette)
        self.painting = {
            "palette": palette,
            "known": {}, "row": 0, "started": now, "seconds": seconds,
        }

    def paint(self, now):
        job = self.painting
        if not job or job["row"] >= self.small.height:
            return
        target = min(self.small.height, math.ceil((now - job["started"]) / job["seconds"] * self.small.height))
        while job["row"] < target and time.monotonic() - now < PAINT_BUDGET:
            paint_row(self.small, self.painted, job["palette"], job["row"], job["known"])
            job["row"] += 1
        self.painted_photo.paste(round_corners(self.painted, CARD))

    def drop_again(self, instant=False):
        if not self.points or len(self.landed) < len(self.points):
            return
        self.dots = drop_dots(self.count)
        self.history = run_epochs(self.points, self.dots)
        self.groups = self.history[0][1]
        self.order = sorted(
            range(len(self.points)),
            key=lambda place: math.dist(self.points[place], self.dots[self.groups[place]]),
        )
        self.dropped = time.monotonic()
        self.shown_joined = None
        self.shown_epoch = None
        self.place_badges()
        if instant:
            self.dropped -= INSTANT
            self.start_painting(time.monotonic(), REPAINT_SECONDS)
        else:
            self.clear_painting()
        self.show_epoch(len(self.history) - 1 if instant else 0)
        self.canvas.itemconfigure("readout", state="hidden")
        self.canvas.itemconfigure(self.swatch, image="")
        self.canvas.itemconfigure("groups", state="normal")
        for item in self.badges[self.count:] + self.counts[self.count:]:
            self.canvas.itemconfigure(item, state="hidden")
        self.canvas.itemconfigure("drop", state="normal")

    def place_badges(self):
        left = self.card_left(2) + PADDING
        for items in (self.badges, self.counts):
            for place, item in enumerate(items[:self.count]):
                self.canvas.coords(item, left + (place + 0.5) * ART[0] / self.count, self.canvas.coords(item)[1])

    def show_epoch(self, epoch):
        if epoch == self.shown_epoch:
            return
        self.shown_epoch = epoch
        dots, groups, loss = self.history[epoch]
        for badge in self.badges:
            self.canvas.itemconfigure(badge, image="")
        self.badge_photos = [
            ImageTk.PhotoImage(group_badge(solid(color), number)) for number, color in enumerate(dots)
        ]
        for badge, photo in zip(self.badges, self.badge_photos):
            self.canvas.itemconfigure(badge, image=photo)
        self.loss_photo = ImageTk.PhotoImage(loss_line([step[2] for step in self.history[:epoch + 1]]))
        self.canvas.itemconfigure(self.loss_art, image=self.loss_photo)
        self.canvas.itemconfigure(self.loss_text, text=f"loss {loss:,.0f}")
        last = len(self.history) - 1
        title = f"{self.count} groups" if epoch == 0 else f"Epoch {epoch}"
        self.canvas.itemconfigure(self.titles[2], text=title + (" · done" if epoch == last else ""))
        if epoch:
            self.show_counts(groups)

    def show_counts(self, groups):
        sizes = Counter(groups)
        for number, item in enumerate(self.counts):
            self.canvas.itemconfigure(item, text=sizes[number])

    def epoch_frame(self, since):
        epoch = 0
        for epoch in range(1, len(self.history)):
            length = epoch_length(epoch)
            if since < length:
                break
            since -= length
        else:
            since = SLOW_EPOCH
        dots, groups, _ = self.history[epoch]
        glide = min(1, since / (GLIDE * epoch_length(epoch)))
        if glide < 1:
            before, groups, _ = self.history[epoch - 1]
            eased = glide * glide * (3 - 2 * glide)
            dots = [
                tuple(a + (b - a) * eased for a, b in zip(start, end)) for start, end in zip(before, dots)
            ]
            self.show_epoch(epoch - 1)
        else:
            self.show_epoch(epoch)
            if epoch == len(self.history) - 1 and not self.painting:
                self.start_painting(time.monotonic(), PAINT_SECONDS)
        links = [(point, group, 1) for point, group in zip(self.points, groups)]
        return [(color, 1) for color in dots], links

    def cluster_frame(self, now):
        since = now - self.dropped
        settled = (len(self.dots) - 1) * DOT_GAP + FALL + JOIN_SECONDS + 2 * LINK_GROW
        if self.dots and since > settled:
            self.shown_joined = len(self.points)
            return self.epoch_frame(since - settled)
        dots = []
        for number, color in enumerate(self.dots):
            fall = (since - number * DOT_GAP) / FALL
            if fall > 0:
                dots.append((color, 1 - (1 - min(1, fall)) ** 3))
        joining = since - (len(self.dots) - 1) * DOT_GAP - FALL
        links = []
        if joining > 0 and self.dots:
            joined = min(len(self.order), math.ceil(joining / JOIN_SECONDS * len(self.order)))
            for turn, place in enumerate(self.order[:joined]):
                age = joining - turn * JOIN_SECONDS / len(self.order)
                links.append((self.points[place], self.groups[place], min(1, age / LINK_GROW)))
        if self.dots and len(links) != self.shown_joined:
            self.shown_joined = len(links)
            self.show_counts(group for _, group, _ in links)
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
        self.paint(now)
        self.cube_photo.paste(self.cube.frame([(color, now - born) for color, born in self.landed], dots, links))
        self.root.after(FRAME_MS, self.animate)
