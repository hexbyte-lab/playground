import random

BEATS = {"rock": "scissors", "paper": "rock", "scissors": "paper"}
COUNTERS = {loser: winner for winner, loser in BEATS.items()}


def choose_move(guess):
    return COUNTERS[guess] if guess else random.choice(list(BEATS))


def judge(you, bot):
    if you == bot:
        return "draw"
    return "win" if BEATS[you] == bot else "loss"
