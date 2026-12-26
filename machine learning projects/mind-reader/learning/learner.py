from accuracy.score import replay_guesses
from dataset.moves import DATA_FILE, load_moves, save_moves
from inference.guess import guess_next
from weights.counter import count_weights, print_weights


class Learner:
    def __init__(self, path=DATA_FILE):
        self.path = path
        self.history = load_moves(path)
        self.weights = count_weights(self.history)
        self.hits = replay_guesses(self.history)

    def guess(self):
        return guess_next(self.weights, self.history[-1]) if self.history else None

    def learn(self, move, guess):
        if guess:
            self.hits.append(guess == move)
        if self.history:
            self.weights[self.history[-1], move] += 1
        self.history.append(move)
        save_moves(self.history, self.path)


if __name__ == "__main__":
    learner = Learner()
    print(f"{len(learner.history)} moves\n")
    print_weights(learner.weights)
    print(f"\nNext guess: {learner.guess()}")
