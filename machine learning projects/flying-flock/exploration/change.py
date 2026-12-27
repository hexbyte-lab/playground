import copy
import random

CHANGE = 0.3


def change_a_little(brain):
    child = copy.deepcopy(brain)
    for neuron in child.neurons + [child.mixer]:
        neuron.weights = [weight + random.gauss(0, CHANGE) for weight in neuron.weights]
        neuron.bias += random.gauss(0, CHANGE)
    return child


def next_brains(best, size):
    changed = [change_a_little(best[number % len(best)]) for number in range(size - 1)]
    return [best[0]] + changed
