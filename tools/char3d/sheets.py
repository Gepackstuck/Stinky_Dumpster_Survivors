import glob
import os
from PIL import Image, ImageDraw

folder = 'tools/_preview/char3d/'
everyone = sorted({f.split(folder)[1].rsplit('_turn_', 1)[0] for f in glob.glob(folder + '*_turn_000.png')})
wanted = os.environ.get('WHO', '1').split(',')
shown = everyone if wanted[0] == '1' else wanted
for who in shown:
    anims = sorted({f.split(who + '_', 1)[1].rsplit('_', 1)[0] for f in glob.glob(folder + who + '_*.png') if '_turn_' not in f})
    sheet = Image.new('RGB', (220 * 6, 200 * len(anims)))
    pen = ImageDraw.Draw(sheet)
    for y, anim in enumerate(anims):
        files = sorted(glob.glob(folder + '%s_%s_*.png' % (who, anim)))
        for x in range(6):
            sheet.paste(Image.open(files[int((x + 0.5) * (len(files) - 1) / 6)]).convert('RGB'), (x * 220, y * 200))
        pen.text((3, y * 200 + 3), anim, fill=(255, 255, 120))
    sheet.save(folder + 'sheet_%s.png' % who)
views = [0, 6, 12, 24]
line = Image.new('RGB', (220 * len(views) * min(3, len(shown)), 200 * ((len(shown) + 2) // 3)))
pen = ImageDraw.Draw(line)
for i, who in enumerate(shown):
    for v, frame in enumerate(views):
        x = (i % 3) * 220 * len(views) + v * 220
        y = (i // 3) * 200
        line.paste(Image.open(folder + '%s_turn_%03d.png' % (who, frame)).convert('RGB'), (x, y))
    pen.text(((i % 3) * 220 * len(views) + 4, (i // 3) * 200 + 4), who, fill=(255, 255, 120))
line.save(folder + 'lineup.png')
