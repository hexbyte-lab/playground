from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from accuracy.score import LUCK, running_accuracy
from interface.theme import ACCENT, BORDER, CARD, MUTED, TEXT


class AccuracyChart:
    def __init__(self, parent):
        self.figure = Figure(figsize=(6.2, 1.9), dpi=100, facecolor=CARD)
        self.axes = self.figure.add_axes((0.075, 0.2, 0.77, 0.72))
        self.canvas = FigureCanvasTkAgg(self.figure, parent)
        self.widget = self.canvas.get_tk_widget()
        self.widget.configure(highlightthickness=0, bg=CARD)

    def draw(self, hits):
        axes = self.axes
        axes.clear()
        axes.set_facecolor(CARD)
        for side in axes.spines.values():
            side.set_visible(False)
        line = running_accuracy(hits)
        last = max(len(line), 10)
        axes.set_xlim(1, last)
        axes.set_ylim(0, 100)
        axes.set_yticks([0, 50, 100], ["0%", "50%", "100%"])
        axes.xaxis.get_major_locator().set_params(integer=True, nbins=6)
        axes.tick_params(colors=MUTED, labelsize=9, length=0)
        axes.grid(axis="y", color=BORDER, linewidth=0.8)
        axes.set_axisbelow(True)
        axes.set_xlabel("Guesses", color=MUTED, fontsize=9)
        axes.axhline(LUCK, color=MUTED, linewidth=1.2, linestyle=(0, (4, 3)))
        end = line[-1] if line else None
        luck_at = LUCK
        if end is not None and abs(end - LUCK) < 14:
            luck_at = end - 14 if end >= LUCK else end + 14
        self.name("Luck 33%", luck_at, MUTED)
        if line:
            axes.plot(range(1, len(line) + 1), line, color=ACCENT, linewidth=2, solid_capstyle="round")
            axes.plot(
                len(line), end, "o", color=ACCENT, markersize=8,
                markeredgecolor=CARD, markeredgewidth=2, clip_on=False,
            )
            self.name(f"Bot {end:.0f}%", end, TEXT)
        self.canvas.draw_idle()

    def name(self, text, height, color):
        self.axes.annotate(
            text, (1, height), xycoords=("axes fraction", "data"), xytext=(12, 0),
            textcoords="offset points", va="center", color=color, fontsize=10, annotation_clip=False,
        )
