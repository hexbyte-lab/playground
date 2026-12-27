import pygame

from features.measure import FEATURES
from interface.theme import (
    ACCENT, BAD, BG, BOLD, BORDER, CARD, FONT, GOOD, MUTED, SENSES, SOFT, TEXT,
    button_face, dot_face, rounded_box,
)
from threshold.flap import THRESHOLD, should_flap

ROWS = {"features": 108, "neurons": 268, "mix": 418, "threshold": 512, "flap": 604}
NODE = 27
SMALL = 21
HOLD = 9


class NetworkView:
    def __init__(self, size):
        self.size = size
        self.card = rounded_box(size, 20, CARD, BORDER)
        self.heading = pygame.font.Font(BOLD, 20)
        self.font = pygame.font.Font(FONT, 17)
        self.number = pygame.font.Font(BOLD, 15)
        self.ring = dot_face(BORDER, NODE + 2)
        self.sense_dots = {name: dot_face(color, SMALL) for name, color in SENSES.items()}
        self.flap_on = button_face("Flap", GOOD, BG)
        self.flap_off = button_face("Flap", SOFT, MUTED, BORDER)

    def spread(self, count):
        room = self.size[0] - 48
        return [24 + room * (number + 0.5) / count for number in range(count)]

    def draw(self, screen, left, top, features, brain, bird):
        view = self.card.copy()
        view.blit(self.heading.render("Neurons" if brain else "You", True, TEXT), (24, 18))
        senses = [(x, ROWS["features"]) for x in self.spread(len(FEATURES))]
        flap_spot = (self.size[0] / 2, ROWS["flap"])
        if brain:
            answer = brain.think(features)
            nodes = [(x, ROWS["neurons"]) for x in self.spread(len(brain.neurons))]
            mix = (self.size[0] / 2, ROWS["mix"])
            for neuron, node in zip(brain.neurons, nodes):
                for value, weight, sense in zip(features, neuron.weights, senses):
                    self.wire(view, sense, node, value * weight)
            for value, weight, node in zip(brain.signals, brain.mixer.weights, nodes):
                self.wire(view, node, mix, value * weight)
            pygame.draw.line(view, BORDER, mix, flap_spot, 3)
            for value, node in zip(brain.signals, nodes):
                self.node(view, node, value)
            self.node(view, mix, answer)
            self.gauge(view, answer)
            flapping = bird.alive and should_flap(answer)
        else:
            you = (self.size[0] / 2, ROWS["neurons"] + 40)
            for sense in senses:
                pygame.draw.aaline(view, MUTED, sense, you)
            pygame.draw.line(view, BORDER, you, flap_spot, 3)
            view.blit(self.ring, self.ring.get_rect(center=you))
            label = self.font.render("you", True, TEXT)
            view.blit(label, label.get_rect(center=you))
            flapping = bird.alive and bird.since_flap < HOLD
        for name, value, spot in zip(FEATURES, features, senses):
            dot = self.sense_dots[name]
            view.blit(dot, dot.get_rect(center=spot))
            text = self.number.render(f"{value:.2f}", True, BG)
            view.blit(text, text.get_rect(center=spot))
            label = self.font.render(name, True, TEXT)
            view.blit(label, label.get_rect(center=(spot[0], spot[1] - 36)))
        face = self.flap_on if flapping else self.flap_off
        view.blit(face, face.get_rect(center=flap_spot))
        screen.blit(view, (left, top))

    def wire(self, view, start, end, push):
        color = ACCENT if push > 0 else BAD
        width = 1 + round(min(1, abs(push)) * 7)
        if width == 1:
            pygame.draw.aaline(view, color, start, end)
            return
        way = pygame.Vector2(end) - pygame.Vector2(start)
        side = way.normalize().rotate(90) * width / 2
        corners = [start + side, end + side, end - side, start - side]
        pygame.draw.polygon(view, color, corners)
        pygame.draw.aalines(view, color, True, corners)

    def node(self, view, spot, value):
        view.blit(self.ring, self.ring.get_rect(center=spot))
        color = pygame.Color(SOFT).lerp(ACCENT if value > 0 else BAD, min(1, abs(value)))
        face = dot_face(color, NODE)
        view.blit(face, face.get_rect(center=spot))
        ink = BG if abs(value) > 0.55 else TEXT
        text = self.number.render(f"{value:+.2f}", True, ink)
        view.blit(text, text.get_rect(center=spot))

    def gauge(self, view, answer):
        left, room, y = 44, self.size[0] - 88, ROWS["threshold"]
        middle = left + room * (THRESHOLD + 1) / 2
        spot = left + room * (answer + 1) / 2
        pygame.draw.rect(view, SOFT, (left, y - 5, room, 10), border_radius=5)
        color = GOOD if should_flap(answer) else MUTED
        area = (min(middle, spot), y - 5, max(2, abs(spot - middle)), 10)
        pygame.draw.rect(view, color, area, border_radius=5)
        pygame.draw.rect(view, TEXT, (middle - 1, y - 13, 3, 26), border_radius=1)
        dot = dot_face(color, 9)
        view.blit(dot, dot.get_rect(center=(spot, y)))
        label = self.font.render("threshold", True, MUTED)
        box = label.get_rect(center=(middle, y + 28))
        pygame.draw.rect(view, CARD, box.inflate(12, 0))
        view.blit(label, box)
