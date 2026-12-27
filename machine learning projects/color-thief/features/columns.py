FEATURES = ("red", "green", "blue")


def make_features(colors):
    return [dict(zip(FEATURES, color)) for color in colors]


def get_column(rows, feature):
    return [row[feature] for row in rows]
