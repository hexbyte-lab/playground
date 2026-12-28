from interface.theme import ACCENT, BORDER, GOOD, MUTED, TEXT, draw_card, rounded_box, write
from learning.lookahead.q_learning import DISCOUNT


class LookaheadCard:
    def __init__(self, area):
        self.area = area

    def draw(self, view, player, trainer):
        area = self.area
        draw_card(view, area, "4  Look ahead")
        write(view, "Q-learning", 15, False, MUTED, midright=(area.right - 20, area.y + 26))
        paid, best, guess = player.lookahead or (None, None, None)
        known = paid is not None
        step = (area.width - 40) / 3
        middle = area.y + 98
        for number, (name, value, color) in enumerate((
            ("This shot", f"{paid}" if known else "–", TEXT),
            ("Next shots", f"{DISCOUNT * best:.1f}" if known else "–", TEXT),
            ("Target", f"{paid + DISCOUNT * best:.1f}" if known else "–", GOOD),
        )):
            x = area.x + 20 + step * (number + 0.5)
            write(view, value, 34, True, color, center=(x, middle))
            write(view, name, 15, False, MUTED, center=(x, middle + 34))
            if number:
                write(view, "+" if number == 1 else "=", 28, True, MUTED, center=(x - step / 2, middle))
        view.blit(rounded_box((area.width - 40, 1), 0, BORDER), (area.x + 20, area.bottom - 58))
        write(view, "It had guessed", 15, False, MUTED, midleft=(area.x + 20, area.bottom - 32))
        write(view, f"{guess:.1f}" if known else "–", 22, True, ACCENT, midright=(area.right - 20, area.bottom - 32))
