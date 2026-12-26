import math

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from accuracy.score import replay_rounds
from dataset.moves import MOVES
from interface.theme import ACCENT, BG, BORDER, CARD, FONTS, ICONS, MUTED, TEXT

SIZE = (440, 795)
AMBER = "#ffb454"
SCALE = 2
NODE = 42
NODES = {"rock": (220, 218), "paper": (112, 432), "scissors": (328, 432)}
LOOP_ANGLES = {"rock": -90, "paper": 130, "scissors": 50}
BEND = 30
LOOP_REACH = 125
POINTS = 60
TAPE = 8
TAPE_Y = 690
TAPE_STEP = 49
TRAVEL = 0.75


def font(size, bold=False):
    return ImageFont.truetype(FONTS + ("seguisb.ttf" if bold else "segoeui.ttf"), size)


def mix(low, high, share):
    pairs = zip(bytes.fromhex(low[1:]), bytes.fromhex(high[1:]))
    return tuple(round(a + (b - a) * share) for a, b in pairs)


def polar(center, angle, distance):
    turn = math.radians(angle)
    return center[0] + distance * math.cos(turn), center[1] + distance * math.sin(turn)


def curve(*anchors):
    path = []
    for step in range(POINTS + 1):
        t = step / POINTS
        points = anchors
        while len(points) > 1:
            points = [
                (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(points, points[1:])
            ]
        path.append(points[0])
    return path


def edge_path(start, end):
    if start == end:
        center, angle = NODES[start], LOOP_ANGLES[start]
        return curve(
            polar(center, angle - 32, NODE + 2), polar(center, angle - 34, LOOP_REACH),
            polar(center, angle + 34, LOOP_REACH), polar(center, angle + 32, NODE + 8),
        )
    a, b = NODES[start], NODES[end]
    heading = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    middle = polar(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), heading - 90, BEND)
    return curve(polar(a, heading - 24, NODE + 2), middle, polar(b, heading + 180 + 24, NODE + 8))


PATHS = {(start, end): edge_path(start, end) for start in MOVES for end in MOVES}


def label_spot(start, end):
    x, y = PATHS[start, end][POINTS // 2]
    if start == end:
        return polar((x, y), LOOP_ANGLES[start], 16)
    a, b = NODES[start], NODES[end]
    heading = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    return polar((x, y), heading - 90, 22)


def draw_arrow(draw, path, color, width):
    spots = [(x * SCALE, y * SCALE) for x, y in path]
    draw.line(spots[:-4], fill=color, width=round(width * SCALE), joint="curve")
    tip, back = spots[-1], spots[-7]
    heading = math.degrees(math.atan2(tip[1] - back[1], tip[0] - back[0]))
    size = (9 + width) * SCALE
    draw.polygon([tip, polar(tip, heading + 152, size), polar(tip, heading - 152, size)], fill=color)


def draw_graph(weights, here=None, yours=None, guessed=None):
    image = Image.new("RGB", (SIZE[0] * SCALE, SIZE[1] * SCALE), BG)
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle(
        (0, 0, image.width - 1, image.height - 1), 20 * SCALE, fill=CARD, outline=BORDER, width=2 * SCALE
    )
    shares = {}
    for start in MOVES:
        total = sum(weights[start, end] for end in MOVES)
        for end in MOVES:
            shares[start, end] = weights[start, end] / total if total else 0
    for edge in sorted(PATHS, key=lambda edge: edge in (yours, guessed)):
        width = 1.5 + 11 * shares[edge]
        if edge == guessed:
            draw_arrow(draw, PATHS[edge], ACCENT, width + (6 if edge == yours else 0))
        if edge == yours:
            draw_arrow(draw, PATHS[edge], AMBER, width)
        if edge not in (yours, guessed):
            draw_arrow(draw, PATHS[edge], mix(BORDER, "#8793a8", shares[edge]), width)
    for move, (x, y) in NODES.items():
        box = [(x - NODE) * SCALE, (y - NODE) * SCALE, (x + NODE) * SCALE, (y + NODE) * SCALE]
        ring = TEXT if move == here else BORDER
        draw.ellipse(box, fill=BG, outline=ring, width=4 * SCALE)
        face = ImageFont.truetype(FONTS + "seguiemj.ttf", 42 * SCALE)
        draw.text((x * SCALE, y * SCALE), ICONS[move], font=face, embedded_color=True, anchor="mm")
    strongest = {
        (start, max(MOVES, key=lambda end: shares[start, end])) for start in MOVES
    }
    for edge in strongest | {yours, guessed} - {None}:
        if shares[edge]:
            x, y = label_spot(*edge)
            ink = TEXT if edge in (yours, guessed) else MUTED
            draw.text(
                (x * SCALE, y * SCALE), f"{shares[edge]:.0%}", font=font(14 * SCALE, True), fill=ink,
                anchor="mm", stroke_width=3 * SCALE, stroke_fill=CARD,
            )
    for x, color, words in ((30, AMBER, "You"), (96, ACCENT, "Bot's guess")):
        draw.ellipse([(x - 5) * SCALE, 27 * SCALE, (x + 5) * SCALE, 37 * SCALE], fill=color)
        draw.text(((x + 12) * SCALE, 32 * SCALE), words, font=font(14 * SCALE), fill=MUTED, anchor="lm")
    draw.line((22 * SCALE, 600 * SCALE, 418 * SCALE, 600 * SCALE), fill=BORDER, width=2 * SCALE)
    return image.resize(SIZE, Image.LANCZOS)


def make_dot(color):
    size = 56
    glow = Image.new("RGBA", (size, size), color + "00")
    draw = ImageDraw.Draw(glow)
    draw.ellipse((14, 14, 42, 42), fill=color + "aa")
    glow = glow.filter(ImageFilter.GaussianBlur(6))
    ImageDraw.Draw(glow).ellipse((20, 20, 36, 36), fill=color)
    return glow


def make_mark():
    mark = Image.new("RGBA", (80, 80), ACCENT + "00")
    ImageDraw.Draw(mark).ellipse((0, 0, 79, 79), fill=ACCENT)
    return mark.resize((10, 10), Image.LANCZOS)


def make_hand(move):
    sprite = Image.new("RGBA", (44, 44), CARD + "00")
    face = ImageFont.truetype(FONTS + "seguiemj.ttf", 28)
    ImageDraw.Draw(sprite).text((22, 22), ICONS[move], font=face, embedded_color=True, anchor="mm")
    return sprite


class BrainView:
    def __init__(self, weights, history):
        self.dots = {"you": make_dot(AMBER), "bot": make_dot(ACCENT)}
        self.hands = {move: make_hand(move) for move in MOVES}
        self.mark = make_mark()
        self.tape = self.read_tape(history)
        self.before = self.after = draw_graph(weights, history[-1] if history else None)
        self.trips = []

    def read_tape(self, history):
        return list(zip(history, replay_rounds(history)))[-(TAPE + 1):]

    def play(self, last, guess, move, weights, history):
        yours = (last, move) if last else None
        guessed = (last, guess) if guess else None
        self.before = draw_graph(weights, last)
        self.after = draw_graph(weights, move, yours, guessed)
        self.trips = [(who, edge) for who, edge in (("bot", guessed), ("you", yours)) if edge]
        self.tape = self.read_tape(history)

    def frame(self, progress=1):
        travelling = progress < TRAVEL and self.trips
        image = (self.before if travelling else self.after).copy()
        if travelling:
            t = progress / TRAVEL
            eased = t * t * (3 - 2 * t)
            matched = len(self.trips) == 2 and self.trips[0][1] == self.trips[1][1]
            for who, edge in self.trips:
                scale = 2 if matched and who == "bot" else 1
                for lag, base in ((0.16, 22), (0.08, 36), (0, 56)):
                    size = base * scale
                    x, y = PATHS[edge][round(max(0, eased - lag) * POINTS)]
                    dot = self.dots[who].resize((size, size))
                    image.paste(dot, (round(x - size / 2), round(y - size / 2)), dot)
        self.draw_tape(image, progress)
        return image

    def draw_tape(self, image, progress):
        slide = max(0, 1 - max(0, progress - TRAVEL) / (1 - TRAVEL))
        visible = self.tape if slide else self.tape[-TAPE:]
        for place, (move, right) in enumerate(reversed(visible)):
            x = 396 - place * TAPE_STEP + slide * TAPE_STEP
            if not 30 <= x <= 400:
                continue
            hand = self.hands[move]
            image.paste(hand, (round(x - 22), TAPE_Y - 22), hand)
            if right:
                image.paste(self.mark, (round(x - 5), TAPE_Y + 32), self.mark)
