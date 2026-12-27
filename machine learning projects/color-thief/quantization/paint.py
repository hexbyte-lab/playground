from clustering.groups import closest_dot


def paint_row(source, canvas, palette, row, known):
    for column in range(source.width):
        color = source.getpixel((column, row))
        if color not in known:
            known[color] = palette[closest_dot(color, palette)]
        canvas.putpixel((column, row), known[color])


def paint_picture(source, palette):
    canvas = source.copy()
    known = {}
    for row in range(source.height):
        paint_row(source, canvas, palette, row, known)
    return canvas
