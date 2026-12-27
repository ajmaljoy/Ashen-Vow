"""Small pixel-art helper used by the Ashen Vow asset generators."""
from PIL import Image, ImageDraw
import math, random

def hexc(h, a=255):
    h = h.lstrip('#')
    if len(h) == 8:
        a = int(h[6:8], 16)
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

def new(w, h):
    return Image.new('RGBA', (w, h), (0, 0, 0, 0))

def outline(img, col='#140c18', diag=False):
    """Add a 1px outline around every opaque region."""
    c = hexc(col)
    w, h = img.size
    src = img.load()
    out = img.copy()
    o = out.load()
    nb = [(1, 0), (-1, 0), (0, 1), (0, -1)]
    if diag:
        nb += [(1, 1), (-1, -1), (1, -1), (-1, 1)]
    for y in range(h):
        for x in range(w):
            if src[x, y][3] == 0:
                for dx, dy in nb:
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and src[nx, ny][3] > 0:
                        o[x, y] = c
                        break
    return out

def line(d, p0, p1, col, w=1):
    d.line([p0, p1], fill=hexc(col) if isinstance(col, str) else col, width=w)

def rect(d, x0, y0, x1, y1, col):
    d.rectangle([x0, y0, x1, y1], fill=hexc(col) if isinstance(col, str) else col)

def ell(d, x0, y0, x1, y1, col):
    d.ellipse([x0, y0, x1, y1], fill=hexc(col) if isinstance(col, str) else col)

def poly(d, pts, col):
    d.polygon(pts, fill=hexc(col) if isinstance(col, str) else col)

def px(img, x, y, col):
    if 0 <= x < img.size[0] and 0 <= y < img.size[1]:
        img.putpixel((int(x), int(y)), hexc(col) if isinstance(col, str) else col)

def sheet(frames):
    w, h = frames[0].size
    s = new(w * len(frames), h)
    for i, f in enumerate(frames):
        s.paste(f, (i * w, 0), f)
    return s

def lerp(a, b, t):
    return a + (b - a) * t

def lerpc(c1, c2, t):
    a, b = hexc(c1) if isinstance(c1, str) else c1, hexc(c2) if isinstance(c2, str) else c2
    return tuple(int(lerp(a[i], b[i], t)) for i in range(4))

def shade(col, f):
    c = hexc(col) if isinstance(col, str) else col
    return '#%02x%02x%02x' % tuple(max(0, min(255, int(c[i] * f))) for i in range(3))

def flip(img):
    return img.transpose(Image.FLIP_LEFT_RIGHT)

def scale(img, k):
    return img.resize((img.size[0] * k, img.size[1] * k), Image.NEAREST)
