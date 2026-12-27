import math

import pygame

from interface.theme import ACCENT, ACCENT_HOVER, BG, BORDER, CARD, MUTED, SHARP, SOFT, TEXT, rounded_box, smooth, words

TALL = 42
ICON = 16


def icon_face(name, color):
    unit = ICON * SHARP
    big = pygame.Surface((unit, unit), pygame.SRCALPHA)

    def shape(*points):
        pygame.draw.polygon(big, color, [(x * unit, y * unit) for x, y in points])

    if name == "Start":
        shape((0.18, 0.06), (0.95, 0.5), (0.18, 0.94))
    elif name == "Pause":
        for x in (0.16, 0.58):
            pygame.draw.rect(big, color, (x * unit, 0.08 * unit, 0.26 * unit, 0.84 * unit), border_radius=SHARP)
    elif name == "Fast":
        shape((0, 0.14), (0.5, 0.5), (0, 0.86))
        shape((0.5, 0.14), (1, 0.5), (0.5, 0.86))
    else:
        area = pygame.Rect(0, 0, unit, unit).inflate(-SHARP * 2, -SHARP * 2)
        pygame.draw.arc(big, color, area, math.radians(70), math.radians(370), 2 * SHARP)
        shape((0.6, -0.02), (1, 0.12), (0.68, 0.4))
    return smooth(big, (ICON, ICON))


def button(name, wide, fill, color, edge=None):
    face = rounded_box((wide, TALL), 13, fill, edge).copy()
    icon, label = icon_face(name, color), words(name, 17, True, color)
    left = (wide - ICON - 8 - label.get_width()) / 2
    face.blit(icon, icon.get_rect(midleft=(left, TALL / 2)))
    face.blit(label, label.get_rect(midleft=(left + ICON + 8, TALL / 2 - 1)))
    return face


class Controls:
    def __init__(self):
        strong, plain = ((ACCENT, BG), (ACCENT_HOVER, BG)), ((CARD, TEXT, BORDER), (SOFT, TEXT, BORDER))
        chosen = ((SOFT, ACCENT_HOVER, ACCENT), (BORDER, ACCENT_HOVER, ACCENT))
        self.faces = {
            key: [button(name, wide, *style) for style in styles]
            for key, name, wide, styles in (
                ("Start", "Start", 100, strong), ("Pause", "Pause", 100, strong),
                ("Fast", "Fast", 88, plain), ("Slow", "Fast", 88, chosen), ("New flock", "New flock", 132, plain),
            )
        }
        self.tabs = {name: words(name, 17, True, TEXT) for name in ("Flock", "You play")}
        self.quiet = {name: words(name, 17, True, MUTED) for name in self.tabs}

    def draw_button(self, screen, name, area, hover):
        screen.blit(self.faces[name][hover], area)

    def tab_areas(self, right, middle):
        wide = {"Flock": 86, "You play": 106}
        box = pygame.Rect(0, 0, sum(wide.values()) + 8, TALL)
        box.midright = right, middle
        flock = pygame.Rect(box.left + 4, box.top + 4, wide["Flock"], TALL - 8)
        return box, {"Flock": flock, "You play": pygame.Rect(flock.right, flock.top, wide["You play"], TALL - 8)}

    def draw_tabs(self, screen, box, areas, chosen, pointer):
        screen.blit(rounded_box(box.size, 13, CARD, BORDER), box)
        for name, area in areas.items():
            if name == chosen:
                screen.blit(rounded_box(area.size, 10, BORDER), area)
            face = (self.tabs if name == chosen or area.collidepoint(pointer) else self.quiet)[name]
            screen.blit(face, face.get_rect(center=(area.centerx, area.centery - 1)))
