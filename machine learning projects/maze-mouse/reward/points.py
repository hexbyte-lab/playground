CHEESE = 100
CAT = -100
STEP = -1


def give_points(cell, cheese, cat):
    if cell == cheese:
        return CHEESE
    if cell == cat:
        return CAT
    return STEP


def round_over(cell, cheese, cat):
    return cell in (cheese, cat)
