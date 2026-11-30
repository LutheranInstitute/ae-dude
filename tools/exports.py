"""Derived exports for the æ dude mark: square icons, favicon, white clone.
Run from the repo root:  python3 tools/exports.py   (needs cairosvg, pillow; neon still needs a PNG at exports/_neon_frame.png
captured from neon/ae-logo-neon-live.html, see README)."""
import re, io, os, cairosvg
from PIL import Image
os.makedirs('exports', exist_ok=True)
SIZES = [1024, 512, 256, 128]
CREAM = (0xF3, 0xEE, 0xE3, 255)

def svg_png(path, w, h):
    return Image.open(io.BytesIO(cairosvg.svg2png(url=path, output_width=w, output_height=h))).convert('RGBA')

def square(img, size, bg, pad=0.06):
    """Fit the whole portrait mark into a square canvas (contain), centred with padding."""
    c = Image.new('RGBA', (size, size), bg)
    inner = int(size * (1 - 2 * pad))
    w, h = img.size; s = inner / max(w, h)
    im = img.resize((max(1, round(w * s)), max(1, round(h * s))), Image.LANCZOS)
    c.alpha_composite(im, ((size - im.width) // 2, (size - im.height) // 2))
    return c

# white clone SVG
s = open('clone/ae-logo-clone.svg').read()
open('clone/ae-logo-clone-white.svg', 'w').write(s.replace('stroke="#000"', 'stroke="#FFFFFF"').replace('vector clone<', 'vector clone (white on transparent)<'))

clone = svg_png('clone/ae-logo-clone.svg', 1080 * 2, 1460 * 2)
pic = Image.open('picasso/ae-logo-picasso.png').convert('RGBA')   # already on cream
for n in SIZES:
    square(clone, n, (0, 0, 0, 0)).save(f'exports/ae-dude-clone-{n}.png', optimize=True)
    square(pic, n, CREAM, pad=0.0).save(f'exports/ae-dude-picasso-{n}.png', optimize=True)
if os.path.exists('exports/_neon_frame.png'):
    neon = Image.open('exports/_neon_frame.png').convert('RGBA')   # already square
    for n in SIZES:
        neon.resize((n, n), Image.LANCZOS).save(f'exports/ae-dude-neon-{n}.png', optimize=True)

# favicon: the æ ligature from the clone, cyan tube on a deep-navy rounded square
ae = re.search(r'<g id="ae">(.*?)</g>', s).group(1)
nums = [float(v) for v in re.findall(r'-?\d+\.?\d*', re.sub(r'id="[^"]*"', '', ae))]
xs, ys = nums[0::2], nums[1::2]
x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
side = max(x1 - x0, y1 - y0) * 1.22; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
vb = f'{cx-side/2:.1f} {cy-side/2:.1f} {side:.1f} {side:.1f}'
fav = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}"><title>æ dude favicon</title>'
       f'<rect x="{cx-side/2:.1f}" y="{cy-side/2:.1f}" width="{side:.1f}" height="{side:.1f}" rx="{side*0.18:.1f}" fill="#00001B"/>'
       f'<g fill="none" stroke="#38C8FF" stroke-width="{side*0.034:.1f}" stroke-linecap="round" stroke-linejoin="round">{ae}</g></svg>')
fav = re.sub(r' id="s\d+"', '', fav)
open('favicon.svg', 'w').write(fav)
big = svg_png('favicon.svg', 256, 256)
big.save('favicon.ico', sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])
print('ae bbox', x0, y0, x1, y1)
