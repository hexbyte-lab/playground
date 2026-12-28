from pathlib import Path

import torch

FILE = Path(__file__).with_name("checkpoint.pt")


class Checkpoint:
    def __init__(self, file=FILE):
        self.file = file
        self.caught = None

    def load(self):
        return torch.load(self.file, weights_only=True)

    def save_record(self, caught, network, aim):
        if self.caught is not None and caught <= self.caught:
            return False
        torch.save({
            "caught": caught,
            "network": network.state_dict(),
            "aim": torch.from_numpy(aim.pay),
        }, self.file)
        self.caught = caught
        return True
