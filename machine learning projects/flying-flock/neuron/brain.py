from features.measure import FEATURES
from neuron.neuron import Neuron

NEURONS = 3


class Brain:
    def __init__(self):
        self.neurons = [Neuron(len(FEATURES)) for _ in range(NEURONS)]
        self.mixer = Neuron(NEURONS)

    def think(self, features):
        self.signals = [neuron.fire(features) for neuron in self.neurons]
        self.answer = self.mixer.fire(self.signals)
        return self.answer
