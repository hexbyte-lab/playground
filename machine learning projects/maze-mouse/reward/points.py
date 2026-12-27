REWARDS = {"cheese": 100, "cat": -100, "step": -1}


def what_happened(cell, cheese, cat):
    return {cat: "cat", cheese: "cheese"}.get(cell, "step")


def give_points(cell, cheese, cat):
    return REWARDS[what_happened(cell, cheese, cat)]


def round_over(cell, cheese, cat):
    return what_happened(cell, cheese, cat) != "step"
