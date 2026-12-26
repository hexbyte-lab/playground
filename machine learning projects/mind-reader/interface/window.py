import time
import tkinter as tk

from PIL import Image, ImageTk

from accuracy.chart import AccuracyChart
from dataset.moves import DATA_FILE, MOVES
from hand_tracking.hands import MIN_EXAMPLES
from interface.brain import BrainView
from interface.sounds import COUNT_SOUND, GO_SOUND, play_sound
from interface.theme import (
    ACCENT, BG, BORDER, CARD, CARD_SIZE, GREEN, MARGIN, MUTED, RED, TEXT,
    frame_card, glow_frames, hand_card, text_card,
)
from learning.learner import Learner
from policy.rules import choose_move, judge

OUTCOMES = {
    "win": ("You win", GREEN, RED),
    "loss": ("Bot wins", RED, GREEN),
    "draw": ("Draw", MUTED, BORDER),
}
BEAT_MS = 700
SHOW_BOT_MS = 350
READ_MS = 500
REVEAL_MS = 1700
PREPARE_MS = 2500
RECORD_MS = 4000
VIDEO_MS = 30
GLOW_HOLD_MS = 250
BRAIN_MS = 1000
FRAME_MS = 25
GLOW_FADE_MS = 50


class App:
    def __init__(self, root, camera, path=DATA_FILE):
        self.root = root
        self.camera = camera
        self.learner = Learner(path)
        self.score = {"win": 0, "loss": 0, "draw": 0}
        self.guess = None
        self.bot = None
        self.timer = None
        self.glow_timer = None
        self.running = False
        self.teaching = False
        self.edge = BORDER
        self.thrown = None
        self.camera_shown = False
        self.move_shown = False
        self.throwing = False

        root.title("Mind Reader")
        root.configure(bg=BG)
        root.resizable(False, False)
        self.backdrop = tk.Label(root, bg=BG, bd=0)
        self.backdrop.place(x=0, y=0)
        page = tk.Frame(root, bg=BG)
        page.pack(side="left", padx=MARGIN, pady=MARGIN)
        self.brain_timer = None
        self.brain_shown = True
        self.brain_view = BrainView(self.learner.weights, self.learner.history)
        self.brain_picture = ImageTk.PhotoImage(self.brain_view.frame())
        self.brain = tk.Label(root, image=self.brain_picture, bg=BG, bd=0)
        self.brain.pack(side="left", padx=(0, MARGIN), pady=MARGIN)
        self.build_header(page)
        self.build_arena(page)
        self.build_result(page)
        self.build_accuracy(page)
        self.build_controls(page)

        self.glow_sets = {}
        self.load_glows()
        root.bind("<Key-b>", lambda event: self.toggle_brain())
        root.bind("<Key-B>", lambda event: self.toggle_brain())
        root.bind("<space>", lambda event: self.toggle())
        root.bind("<Key-t>", lambda event: self.teach())
        root.bind("<Key-T>", lambda event: self.teach())
        root.bind("<Key-c>", lambda event: self.toggle_view())
        root.bind("<Key-C>", lambda event: self.toggle_view())
        root.bind("<Key-m>", lambda event: self.toggle_move())
        root.bind("<Key-M>", lambda event: self.toggle_move())
        self.refresh()
        self.show_video()

    def load_glows(self):
        self.root.update_idletasks()
        size = (self.root.winfo_reqwidth(), self.root.winfo_reqheight())
        if size not in self.glow_sets:
            colors = {"win": GREEN, "loss": RED, "throw": ACCENT}
            self.glow_sets[size] = {
                name: [ImageTk.PhotoImage(frame) for frame in glow_frames(size, color)]
                for name, color in colors.items()
            }
        self.glows = self.glow_sets[size]

    def toggle_brain(self):
        if self.glow_timer:
            self.root.after_cancel(self.glow_timer)
            self.glow_timer = None
        self.backdrop.configure(image="")
        self.brain_shown = not self.brain_shown
        if self.brain_shown:
            self.brain.pack(side="left", padx=(0, MARGIN), pady=MARGIN)
        else:
            self.brain.pack_forget()
        self.brain_button.configure(text="Hide graph  (B)" if self.brain_shown else "Show graph  (B)")
        self.load_glows()

    def animate_brain(self, started):
        progress = min(1, (time.monotonic() - started) * 1000 / BRAIN_MS)
        self.brain_picture.paste(self.brain_view.frame(progress))
        self.brain_timer = None
        if progress < 1:
            self.brain_timer = self.root.after(FRAME_MS, self.animate_brain, started)

    def label(self, parent, text="", color=TEXT, size=12, weight="normal"):
        family = "Segoe UI Semibold" if weight == "bold" else "Segoe UI"
        return tk.Label(parent, text=text, bg=parent["bg"], fg=color, font=(family, size), bd=0)

    def build_header(self, page):
        row = tk.Frame(page, bg=BG)
        row.pack(fill="x", pady=(0, 16))
        self.label(row, "Mind Reader", size=20, weight="bold").pack(side="left")
        self.tallies = {}
        for key, name in (("draw", "Draws"), ("loss", "Bot"), ("win", "You")):
            self.tallies[key] = self.label(row, "0", size=20, weight="bold")
            self.tallies[key].pack(side="right", padx=(8, 0))
            self.label(row, name, MUTED).pack(side="right", padx=(28, 0))

    def build_arena(self, page):
        row = tk.Frame(page, bg=BG)
        row.pack()
        self.you_card = ImageTk.PhotoImage(text_card("Starting camera", MUTED, 24))
        self.bot_card = ImageTk.PhotoImage(text_card("Ready?", TEXT, 64, caption="Press Space to start"))
        self.names = []
        for column, picture in enumerate((self.you_card, self.bot_card)):
            left = (0, 12) if column == 0 else (12, 0)
            tk.Label(row, image=picture, bg=BG, bd=0).grid(row=0, column=column, padx=left)
            name = self.label(row, "You" if column == 0 else "Bot", MUTED, 13)
            name.grid(row=1, column=column, pady=(10, 0))
            self.names.append(name)

    def build_result(self, page):
        self.result = self.label(page, "Throw on the chime", size=24, weight="bold")
        self.result.pack(pady=(10, 0))
        self.thought = self.label(page, "", MUTED, 13)
        self.thought.pack(pady=(2, 16))

    def build_accuracy(self, page):
        card = tk.Frame(page, bg=CARD, highlightbackground=BORDER, highlightcolor=BORDER, highlightthickness=1)
        card.pack(fill="x")
        side = tk.Frame(card, bg=CARD)
        side.pack(side="left", padx=(24, 8), pady=16)
        self.label(side, "Guess accuracy", MUTED, 12).pack(anchor="w")
        self.accuracy = self.label(side, size=36, weight="bold")
        self.accuracy.pack(anchor="w")
        self.chart = AccuracyChart(card)
        self.chart.widget.pack(side="right", padx=(0, 12), pady=8)

    def build_controls(self, page):
        row = tk.Frame(page, bg=BG)
        row.pack(fill="x", pady=(16, 0))
        self.play_button = self.button(row, "Start  (Space)", self.toggle, ACCENT, BG)
        self.play_button.pack(side="left")
        self.button(row, "Teach my hand  (T)", self.teach, CARD, TEXT).pack(side="left", padx=12)
        self.view_button = self.button(row, "Show camera  (C)", self.toggle_view, CARD, TEXT)
        self.view_button.pack(side="right")
        self.move_button = self.button(row, "Show my move  (M)", self.toggle_move, CARD, TEXT)
        self.move_button.pack(side="right", padx=12)
        self.brain_button = self.button(row, "Hide graph  (B)", self.toggle_brain, CARD, TEXT)
        self.brain_button.pack(side="right")

    def button(self, parent, text, action, fill, ink):
        return tk.Button(
            parent, text=text, command=action, bg=fill, fg=ink, activebackground=BORDER,
            activeforeground=TEXT, font=("Segoe UI Semibold", 12), relief="flat", bd=0,
            padx=15, pady=10, cursor="hand2", takefocus=0,
        )

    def after(self, delay, action, *args):
        self.timer = self.root.after(delay, action, *args)

    def stop_timer(self):
        if self.timer:
            self.root.after_cancel(self.timer)
            self.timer = None

    def show_bot(self, picture):
        self.bot_card.paste(picture)

    def show_video(self):
        if self.camera.error:
            self.you_card.paste(text_card("No camera", RED, 32))
            if self.teaching:
                self.stop_teaching("Camera lost, nothing learned", RED)
            if self.running:
                self.toggle()
            self.names[0].configure(text=self.camera.error, fg=RED)
            return
        if self.camera.frame is not None:
            move = self.thrown or self.camera.move
            self.you_card.paste(self.draw_you(move))
            if move and self.move_shown:
                self.names[0].configure(text=f"You: {move}", fg=TEXT)
            else:
                found = self.camera.hand_visible
                self.names[0].configure(text="You" if found else "No hand found", fg=MUTED)
        self.root.after(VIDEO_MS, self.show_video)

    def draw_you(self, move):
        if self.camera_shown:
            return frame_card(Image.fromarray(self.camera.frame).resize(CARD_SIZE), self.edge)
        if self.teaching:
            found = self.camera.hand_visible
            return text_card("Hand found" if found else "No hand found", GREEN if found else RED, 40)
        if self.throwing:
            return text_card("Throw!", ACCENT, 80, self.edge)
        if not self.move_shown:
            return text_card("You", MUTED, 64, self.edge)
        if move:
            return hand_card(move, self.edge)
        return text_card("?", MUTED, edge=self.edge)

    def toggle_move(self):
        self.move_shown = not self.move_shown
        self.move_button.configure(text="Hide my move  (M)" if self.move_shown else "Show my move  (M)")

    def toggle_view(self):
        self.camera_shown = not self.camera_shown
        self.view_button.configure(text="Hide camera  (C)" if self.camera_shown else "Show camera  (C)")

    def flash(self, outcome):
        if self.glow_timer:
            self.root.after_cancel(self.glow_timer)
        self.glow_step(self.glows[outcome], 0)

    def glow_step(self, frames, step):
        self.backdrop.configure(image=frames[step])
        self.glow_timer = None
        if step + 1 < len(frames):
            delay = GLOW_FADE_MS if step else GLOW_HOLD_MS
            self.glow_timer = self.root.after(delay, self.glow_step, frames, step + 1)

    def teach(self):
        if self.teaching or self.camera.error or self.camera.frame is None:
            return
        if self.running:
            self.toggle()
        self.teaching = True
        self.examples = {}
        self.edge = BORDER
        self.thrown = None
        self.thought.configure(text="")
        self.names[1].configure(text="Copy this shape", fg=MUTED)
        self.prepare(list(MOVES))

    def prepare(self, moves):
        self.show_bot(hand_card(moves[0], caption=f"Next: {moves[0]}"))
        self.result.configure(text=f"Get your {moves[0]} ready", fg=TEXT)
        play_sound(COUNT_SOUND)
        self.after(PREPARE_MS, self.record, moves)

    def record(self, moves):
        self.show_bot(hand_card(moves[0], ACCENT, "Recording"))
        self.result.configure(text="Hold it and tilt slowly", fg=TEXT)
        play_sound(GO_SOUND)
        self.camera.recording = []
        self.after(RECORD_MS, self.finish_shape, moves)

    def finish_shape(self, moves):
        rows, self.camera.recording = self.camera.recording, None
        if len(rows) < MIN_EXAMPLES:
            self.stop_teaching(f"Couldn't see your {moves[0]}. Add light and try again", RED)
            return
        self.examples[moves[0]] = rows
        if moves[1:]:
            self.prepare(moves[1:])
            return
        self.camera.shapes.save(self.examples)
        self.stop_teaching("Learned your hand", GREEN)

    def stop_teaching(self, message, color):
        self.stop_timer()
        self.camera.recording = None
        self.teaching = False
        self.show_bot(text_card("Ready?", TEXT, 64, caption="Press Space to start"))
        self.names[1].configure(text="Bot", fg=MUTED)
        self.result.configure(text=message, fg=color)

    def toggle(self):
        if self.teaching:
            return
        if not self.running and (self.camera.error or self.camera.frame is None):
            return
        self.stop_timer()
        self.throwing = False
        self.running = not self.running
        self.play_button.configure(text="Pause  (Space)" if self.running else "Start  (Space)")
        if self.running:
            self.countdown(3)
        else:
            self.edge = BORDER
            self.thrown = None
            self.show_bot(text_card("Paused", MUTED, 64, caption="Press Space to continue"))
            self.names[1].configure(text="Bot", fg=MUTED)
            self.result.configure(text="")
            self.thought.configure(text="")

    def countdown(self, number):
        play_sound(GO_SOUND if number == 1 else COUNT_SOUND)
        self.show_bot(text_card(str(number), ACCENT if number == 1 else TEXT))
        if number == 3:
            self.edge = BORDER
            self.thrown = None
            self.names[1].configure(text="Bot", fg=MUTED)
            self.result.configure(text="")
            self.thought.configure(text="")
        if number > 1:
            self.after(BEAT_MS, self.countdown, number - 1)
            return
        self.guess = self.learner.guess()
        self.bot = choose_move(self.guess)
        self.throwing = True
        self.edge = ACCENT
        self.flash("throw")
        self.result.configure(text="")
        self.after(SHOW_BOT_MS, self.reveal)

    def reveal(self):
        self.show_bot(hand_card(self.bot))
        self.names[1].configure(text=f"Bot: {self.bot}", fg=TEXT)
        self.after(READ_MS, self.read_hand)

    def read_hand(self):
        self.throwing = False
        self.edge = BORDER
        move = self.camera.read_move()
        if move:
            self.play(move)
        else:
            self.result.configure(text="Couldn't read your hand", fg=MUTED)
            self.thought.configure(text="Not counted")
        self.after(REVEAL_MS, self.countdown, 3)

    def play(self, move):
        self.thrown = move
        outcome = judge(move, self.bot)
        self.score[outcome] += 1
        message, color, bot_edge = OUTCOMES[outcome]
        self.edge = color if outcome != "draw" else BORDER
        self.show_bot(hand_card(self.bot, bot_edge))
        self.result.configure(text=message, fg=color)
        if outcome != "draw":
            self.flash(outcome)
        self.thought.configure(text=f"You threw {move}")
        last = self.learner.history[-1] if self.learner.history else None
        self.learner.learn(move, self.guess)
        self.brain_view.play(last, self.guess, move, self.learner.weights, self.learner.history)
        if self.brain_timer:
            self.root.after_cancel(self.brain_timer)
        self.animate_brain(time.monotonic())
        self.refresh()

    def refresh(self):
        for key, tally in self.tallies.items():
            tally.configure(text=str(self.score[key]))
        hits = self.learner.hits
        self.accuracy.configure(text=f"{100 * sum(hits) / len(hits):.0f}%" if hits else "No data")
        self.chart.draw(hits)
