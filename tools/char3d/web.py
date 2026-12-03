import base64
import glob
import io
import os
import sys

from PIL import Image

FOLDER = 'tools/_preview/char3d/'
LIMIT = 505000
SIZES = ((48, 2, 1.0), (32, 2, 1.0), (32, 3, 1.0), (24, 3, 0.85), (24, 4, 0.75), (16, 4, 0.7), (16, 5, 0.6))
PAGE = '''<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>%s</title>
<style>body{margin:0;padding:10px;background:var(--background,#fff);color:var(--foreground,#171717);font-family:var(--font-sans,system-ui)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:8px}
figure{margin:0;border:1px solid var(--border,#ddd);border-radius:var(--radius,8px);overflow:hidden;background:var(--card,#fff)}
img{display:block;width:100%%;image-rendering:pixelated;background:#1a0e26}figcaption{padding:5px 8px;font-size:12px;color:var(--card-foreground,#171717)}</style>
<div class="grid">%s</div>'''


def gif(who, anim, colors, step, scale):
    files = sorted(glob.glob(FOLDER + '%s_%s_*.png' % (who, anim)))[::step]
    frames = [Image.open(f).convert('RGB').crop((10, 10, 210, 190)) for f in files]
    if scale != 1.0:
        frames = [f.resize((int(f.width * scale), int(f.height * scale)), Image.NEAREST) for f in frames]
    palette = Image.new('RGB', (frames[0].width, frames[0].height * 4))
    for i in range(4):
        palette.paste(frames[int(i * (len(frames) - 1) / 3)], (0, frames[0].height * i))
    palette = palette.quantize(colors=colors, method=Image.MEDIANCUT)
    out = [f.quantize(palette=palette, dither=Image.NONE) for f in frames]
    durations = [50 * step] * len(out)
    if anim == 'death':
        durations[-1] = 1200
    data = io.BytesIO()
    out[0].save(data, 'GIF', save_all=True, append_images=out[1:], duration=durations, loop=0, optimize=True)
    return base64.b64encode(data.getvalue()).decode()


def main():
    name, title = sys.argv[1], sys.argv[2]
    entries = [spec.split(':', 2) for spec in sys.argv[3:]]
    for colors, step, scale in SIZES:
        cards = ''.join('<figure><img alt="%s" src="data:image/gif;base64,%s"><figcaption>%s</figcaption></figure>' % (label, gif(who, anim, colors, step, scale), label) for who, anim, label in entries)
        html = PAGE % (title, cards)
        if len(html.encode()) < LIMIT:
            break
    path = os.path.join(os.environ['ORCA_CHAT_SCRATCH_DIR'], name + '.html')
    open(path, 'w').write(html)
    print(name, colors, step, scale, len(html.encode()) // 1024, 'KB')


main()
