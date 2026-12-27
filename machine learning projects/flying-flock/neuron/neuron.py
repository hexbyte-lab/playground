import math
import random


class Neuron:
    def __init__(self, inputs):
        self.weights = [random.uniform(-1, 1) for _ in range(inputs)]
        self.bias = random.uniform(-1, 1)

    def fire(self, numbers):
        mix = sum(number * weight for number, weight in zip(numbers, self.weights))
        return math.tanh(mix + self.bias)
