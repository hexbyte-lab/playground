import json
from pathlib import Path

DATA_FILE = Path(__file__).with_name("hand_moves.json")
MOVES = ("rock", "paper", "scissors")


def load_moves(path=DATA_FILE):
    return json.loads(path.read_text()) if path.exists() else []


def save_moves(history, path=DATA_FILE):
    path.write_text(json.dumps(history))


def make_pairs(history):
    return list(zip(history, history[1:]))
