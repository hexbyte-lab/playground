REWARD = {"hit": 1, "miss": -3}
BLOCK = 1


def give(event):
    return REWARD.get(event, 0)


def pay(blocks):
    return BLOCK * blocks
