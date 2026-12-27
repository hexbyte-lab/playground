import random

from PIL import Image, ImageOps

SAMPLE_SIZE = 600


def load_picture(path):
    with Image.open(path) as picture:
        return ImageOps.exif_transpose(picture).convert("RGB")


def pick_pixels(picture, count=SAMPLE_SIZE):
    width, height = picture.size
    total = width * height
    picks = random.sample(range(total), min(count, total))
    spots = [(pick % width, pick // width) for pick in picks]
    colors = [picture.getpixel(spot) for spot in spots]
    return spots, colors
