#!/usr/bin/env python3
from PIL import Image, ImageDraw

INK = (26, 6, 2, 255)
EMBER, GOLD, YELLOW, GLARE = (226, 110, 0, 255), (255, 186, 0, 255), (255, 236, 30, 255), (255, 255, 214, 255)
DEEP, RED, HOT, ROSE, WHITE = (150, 0, 18, 255), (240, 14, 30, 255), (255, 70, 52, 255), (255, 176, 160, 255), (255, 255, 255, 255)


def capsule(draw, left, frame):
    draw.rounded_rectangle((left, frame, left + 19, 10 - frame), radius=5 - frame, fill=INK)
    draw.rounded_rectangle((left + 1, 1 + frame, left + 18, 9 - frame), radius=4 - frame, fill=EMBER)
    draw.rounded_rectangle((left + 4, 2, left + 18, 8), radius=3, fill=GOLD)
    draw.rounded_rectangle((left + 7 - frame * 2, 3, left + 17, 7), radius=2, fill=YELLOW)
    draw.rectangle((left + 11 - frame, 4, left + 16, 5), fill=GLARE)
    draw.point((left + 3 + frame, 3), fill=YELLOW)


def orb(draw, left, frame):
    grow = frame
    draw.ellipse((left + 2 - grow, 2 - grow, left + 15 + grow, 15 + grow), fill=INK)
    draw.ellipse((left + 3 - grow, 3 - grow, left + 14 + grow, 14 + grow), fill=DEEP)
    draw.ellipse((left + 3, 3, left + 13 + grow, 13 + grow), fill=RED)
    draw.ellipse((left + 5, 4, left + 12, 12), fill=HOT)
    draw.ellipse((left + 6 - grow, 6 - grow, left + 11 + grow, 11 + grow), fill=ROSE)
    draw.ellipse((left + 7 - grow, 7, left + 10 + grow, 10), fill=WHITE)
    draw.point((left + 5, 13 - frame), fill=ROSE)


def sheet(width, height, painter, name):
    image = Image.new("RGBA", (width * 2, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    for frame in range(2):
        painter(draw, frame * width, frame)
    image.save("assets/hd/sprites/%s.png" % name)
    preview = Image.new("RGBA", image.size, (38, 34, 58, 255))
    preview.alpha_composite(image)
    preview.resize((image.width * 12, image.height * 12), Image.NEAREST).save("tools/_preview/%s.png" % name)


sheet(20, 11, capsule, "shot_capsule")
sheet(18, 18, orb, "shot_orb")
