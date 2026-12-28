import json
from pathlib import Path

FILE = Path(__file__).with_name("best.json")


class HighScore:
    def __init__(self, file=FILE):
        self.file = file
        self.best = json.loads(file.read_text())["best"] if file.exists() else 0

    def beat(self, score):
        if score <= self.best:
            return False
        self.best = score
        self.file.write_text(json.dumps({"best": score}))
        return True
