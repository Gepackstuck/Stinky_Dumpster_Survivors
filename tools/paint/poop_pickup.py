import json
import os

from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
OUT = os.path.join(ROOT, "assets", "hd", "sprites", "xp_pixel.png")
MANIFEST = os.path.join(ROOT, "assets", "hd", "manifest.json")
CELL = 14
INK = (22, 10, 6, 255)
SHADES = [
    ((118, 66, 30, 255), (172, 106, 50, 255), (78, 40, 20, 255)),
    ((152, 92, 36, 255), (212, 146, 64, 255), (102, 58, 24, 255)),
    ((130, 106, 36, 255), (186, 162, 62, 255), (86, 68, 24, 255)),
    ((134, 58, 38, 255), (192, 98, 64, 255), (88, 34, 26, 255)),
]
SHAPES = [
    [(2, 8, 11, 12), (3, 5, 10, 9), (5, 2, 8, 6)],
    [(1, 8, 9, 12), (5, 6, 12, 11), (4, 4, 8, 8)],
    [(1, 7, 12, 12), (3, 5, 9, 10), (7, 4, 11, 8)],
    [(3, 9, 10, 12), (4, 7, 9, 10), (4, 4, 9, 8), (6, 1, 8, 5)],
]


def draw(shape, shade):
    base, light, dark = shade
    image = Image.new("RGBA", (CELL, CELL), (0, 0, 0, 0))
    pen = ImageDraw.Draw(image)
    for x0, y0, x1, y1 in SHAPES[shape]:
        box = [x0, y0 + 1, x1, y1 + 1]
        pen.ellipse([box[0] - 1, box[1] - 1, box[2] + 1, box[3] + 1], fill=INK)
        pen.ellipse(box, fill=base)
        pen.line([(box[0] + 1, box[3] - 1), (box[2] - 1, box[3] - 1)], fill=dark)
        pen.line([(box[0] + 2, box[1] + 1), (box[0] + 3, box[1] + 1)], fill=light)
    top = SHAPES[shape][-1]
    pen.point((top[0] + 1, top[1] + 2), fill=(255, 232, 170, 255))
    if shape == 2:
        pen.point((5, 9), fill=(232, 222, 190, 255))
        pen.point((6, 9), fill=INK)
    if shape == 1:
        pen.point((10, 3), fill=INK)
        pen.point((11, 2), fill=(190, 200, 210, 255))
        pen.point((9, 2), fill=(190, 200, 210, 255))
    return image


def main():
    count = len(SHAPES) * len(SHADES)
    sheet = Image.new("RGBA", (CELL * count, CELL), (0, 0, 0, 0))
    for shape in range(len(SHAPES)):
        for index, shade in enumerate(SHADES):
            sheet.paste(draw(shape, shade), ((shape * len(SHADES) + index) * CELL, 0))
    sheet.save(OUT)
    manifest = json.load(open(MANIFEST))
    manifest["sprites/xp_pixel.png"] = {"h": count, "v": 1, "scale": 1.0, "pixel": True, "generic": True}
    with open(MANIFEST, "w") as file:
        json.dump(manifest, file, indent=1, sort_keys=True)
    return sheet


if __name__ == "__main__":
    main()
