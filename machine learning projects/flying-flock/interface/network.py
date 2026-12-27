import pygame

from features.measure import FEATURES
from interface.theme import (
    ACCENT, BAD, BG, BORDER, CARD, GOOD, MUTED, SENSES, SOFT, TEXT,
    bar, blend, card_face, dot_face, pill, smooth, write,
)
from threshold.flap import THRESHOLD, should_flap

ROWS = {"features": 104, "neurons": 212, "mix": 306, "threshold": 364, "flap": 432}
NODE = 25
SMALL = 21
HOLD = 9
TWICE = 2
BENDS = 16
FAINTEST = 0.25


class NetworkView:
    def __init__(self, size):
        self.size = size
        self.cards = {title: card_face(size, title) for title in ("Neurons", "You")}
        self.big = pygame.Surface((size[0] * TWICE, size[1] * TWICE), pygame.SRCALPHA)
        self.flap_on = pill("Flap", 20, GOOD, BG, 42)
        self.flap_off = pill("Flap", 20, SOFT, MUTED, 42)

    def spread(self, count):
        room = self.size[0] - 40
        return [20 + room * (number + 0.5) / count for number in range(count)]

    def draw(self, screen, left, top, features, brain, bird, bird_face):
        view = self.cards["Neurons" if brain else "You"].copy()
        view.blit(bird_face, bird_face.get_rect(center=(self.size[0] - 36, 28)))
        senses = [(x, ROWS["features"]) for x in self.spread(len(FEATURES))]
        middle = self.size[0] / 2
        flap_spot = (middle, ROWS["flap"])
        self.big.fill((0, 0, 0, 0))
        if brain:
            answer = brain.think(features)
            nodes = [(x, ROWS["neurons"]) for x in self.spread(len(brain.neurons))]
            mix = (middle, ROWS["mix"])
            wires = [
                (value * weight, sense, node)
                for neuron, node in zip(brain.neurons, nodes)
                for value, weight, sense in zip(features, neuron.weights, senses)
            ] + [(value * weight, node, mix) for value, weight, node in zip(brain.signals, brain.mixer.weights, nodes)]
            for push, start, end in sorted(wires, key=lambda wire: abs(wire[0])):
                self.wire(start, end, push)
            self.curve(mix, flap_spot, 2, BORDER)
            view.blit(smooth(self.big, self.size), (0, 0))
            for value, node in zip(brain.signals, nodes):
                self.node(view, node, value)
            self.node(view, mix, answer)
            self.gauge(view, answer)
            flapping = bird.alive and should_flap(answer)
        else:
            you = (middle, (ROWS["neurons"] + ROWS["mix"]) / 2)
            for name, sense in zip(FEATURES, senses):
                self.curve(sense, you, 2.5, blend(SENSES[name], CARD, 0.35))
            self.curve(you, flap_spot, 2.5, BORDER)
            view.blit(smooth(self.big, self.size), (0, 0))
            self.disc(view, you, SOFT)
            write(view, "you", 17, True, center=(you[0], you[1] - 1))
            flapping = bird.alive and bird.since_flap < HOLD
        for name, value, spot in zip(FEATURES, features, senses):
            for color, radius in ((CARD, SMALL + 3), (SENSES[name], SMALL)):
                dot = dot_face(color, radius)
                view.blit(dot, dot.get_rect(center=spot))
            write(view, f"{value:.2f}", 15, True, BG, center=spot)
            write(view, name, 16, color=MUTED, center=(spot[0], spot[1] - 35))
        face = self.flap_on if flapping else self.flap_off
        view.blit(face, face.get_rect(center=flap_spot))
        screen.blit(view, (left, top))

    def wire(self, start, end, push):
        strong = min(1, abs(push))
        color = blend(CARD, ACCENT if push > 0 else BAD, FAINTEST + (1 - FAINTEST) * strong ** 0.6)
        self.curve(start, end, 1.2 + strong * 5, color)

    def curve(self, start, end, width, color):
        (x1, y1), (x2, y2) = start, end
        spots = []
        for number in range(BENDS + 1):
            part = number / BENDS
            ease = part * part * (3 - 2 * part)
            spots.append(pygame.Vector2(x1 + (x2 - x1) * ease, y1 + (y2 - y1) * part) * TWICE)
        near, far = [], []
        for number, spot in enumerate(spots):
            way = spots[min(number + 1, BENDS)] - spots[max(number - 1, 0)]
            side = way.normalize().rotate(90) * width * TWICE / 2
            near.append(spot + side)
            far.append(spot - side)
        pygame.draw.polygon(self.big, color, near + far[::-1])

    def disc(self, view, spot, color):
        for ink, radius in ((CARD, NODE + 4), (BORDER, NODE + 1), (color, NODE - 1)):
            face = dot_face(ink, radius)
            view.blit(face, face.get_rect(center=spot))

    def node(self, view, spot, value):
        strength = round(min(1, abs(value)) * 20) / 20
        self.disc(view, spot, tuple(blend(SOFT, ACCENT if value > 0 else BAD, strength)))
        ink = BG if strength > 0.5 else TEXT
        write(view, f"{value:+.2f}", 15, True, ink, center=(spot[0], spot[1] - 1))

    def gauge(self, view, answer):
        left, room, y = 44, self.size[0] - 88, ROWS["threshold"]
        middle = left + room * (THRESHOLD + 1) / 2
        spot = left + room * (answer + 1) / 2
        color = GOOD if should_flap(answer) else MUTED
        bar(view, SOFT, pygame.Rect(left, y - 4, room, 8))
        bar(view, color, pygame.Rect(round(min(middle, spot)), y - 4, round(abs(spot - middle)), 8))
        bar(view, TEXT, pygame.Rect(round(middle) - 3, y - 11, 6, 22))
        for ink, radius in ((CARD, 11), (color, 8)):
            dot = dot_face(ink, radius)
            view.blit(dot, dot.get_rect(center=(spot, y)))
        write(view, "threshold", 15, color=MUTED, midleft=(middle + 14, y + 22))
