from pix import *
import math, random

OUT = '#140c18'
T = {  # tile palettes: base, light, dark, top (grass/edge), accent
    'ember': dict(base='#3a2a30', light='#5a3e40', dark='#22161c', top='#7a4a3a', acc='#ff7a2a', mortar='#1a1014'),
    'root': dict(base='#33402e', light='#4c5c40', dark='#1e281c', top='#5a9a38', acc='#a8e050', mortar='#161e14'),
    'tide': dict(base='#24485a', light='#356a80', dark='#14303e', top='#3a8a8a', acc='#5ae0f0', mortar='#0e2230'),
    'stone': dict(base='#56565e', light='#76767e', dark='#3a3a42', top='#8a8a90', acc='#e0c890', mortar='#2a2a30'),
    'gale': dict(base='#6a7088', light='#9098b0', dark='#4a5068', top='#e8ecf8', acc='#c8e0ff', mortar='#3a4058'),
    'forge': dict(base='#3a1c22', light='#5a2a30', dark='#200e12', top='#8a5a2a', acc='#ffd040', mortar='#14080a'),
}


def brick(img, x0, y0, p, rnd):
    d = ImageDraw.Draw(img)
    rect(d, x0, y0, x0 + 15, y0 + 15, p['base'])
    # brick rows of 4px offset
    for r in range(4):
        y = y0 + r * 4
        rect(d, x0, y + 3, x0 + 15, y + 3, p['mortar'])
        off = 0 if r % 2 == 0 else 4
        for bx in range(-4, 16, 8):
            xx = x0 + bx + off
            if x0 <= xx <= x0 + 15:
                rect(d, xx, y, xx, y + 2, p['mortar'])
            # highlight top-left of each brick
            hx = max(x0, xx + 1)
            if hx <= x0 + 15:
                rect(d, hx, y, min(x0 + 15, xx + 6), y, p['light'])
    for _ in range(6):
        px(img, x0 + rnd.randint(0, 15), y0 + rnd.randint(0, 15), p['dark'])


def tileset(name):
    p = T[name]
    rnd = random.Random(hash(name) & 0xffff)
    img = new(16 * 8, 16 * 2)
    d = ImageDraw.Draw(img)
    for i in range(8):
        brick(img, i * 16, 0, p, rnd)
    # 0 fill: darken a bit
    # 1 top, 2 topleft, 3 topright: top edge cap
    def cap(x0, left=False, right=False):
        rect(d, x0, 0, x0 + 15, 3, p['top'])
        rect(d, x0, 0, x0 + 15, 0, shade(p['top'], 1.25))
        rect(d, x0, 4, x0 + 15, 4, shade(p['top'], .6))
        if name == 'root':
            for k in range(0, 16, 3):
                px(img, x0 + k, 5 + (k % 2), p['top']); px(img, x0 + k + 1, 4 + (k % 3), p['top'])
        if name == 'gale':  # snow/cloud lip
            for k in range(0, 16, 4):
                px(img, x0 + k + 1, 5, p['top'])
        if name == 'ember' or name == 'forge':
            for k in range(2, 16, 5):
                px(img, x0 + k, 2, p['acc'])
        if left:
            rect(d, x0, 0, x0 + 1, 15, p['dark'])
        if right:
            rect(d, x0 + 14, 0, x0 + 15, 15, p['dark'])
    cap(16); cap(32, left=True); cap(48, right=True)
    rect(d, 64, 0, 65, 15, p['dark'])  # 4 left wall
    rect(d, 94, 0, 95, 15, p['dark'])  # 5 right wall
    cap(96, left=True, right=True)    # 6 pillar top
    # 7 one-way plank platform
    rect(d, 112, 0, 127, 15, (0, 0, 0, 0))
    rect(d, 112, 0, 127, 5, '#6a4628' if name not in ('gale', 'tide') else ('#c8ccd8' if name == 'gale' else '#3a6a6a'))
    rect(d, 112, 0, 127, 0, '#9a6a3a' if name not in ('gale', 'tide') else '#ffffff')
    for k in (115, 123):
        rect(d, k, 6, k + 1, 9, '#4a3020')
    rect(d, 112, 5, 127, 5, OUT)
    # second row: background wall tile (8) - darker, non-colliding; 9 crack block; 10 spikes
    brick(img, 0, 16, dict(p, base=shade(p['base'], .55), light=shade(p['light'], .55), dark=shade(p['dark'], .5),
                           mortar=shade(p['mortar'], .6)), rnd)
    # 9 cracked/breakable
    brick(img, 16, 16, dict(p, base=shade(p['base'], 1.2)), rnd)
    for (a, b_) in [((19, 18), (24, 24)), ((24, 24), (22, 30)), ((24, 24), (29, 22))]:
        line(d, a, b_, OUT, 1)
    rect(d, 16, 16, 31, 16, p['acc'])
    # 10 spikes
    for k in range(4):
        poly(d, [(32 + k * 4, 31), (34 + k * 4, 22), (35 + k * 4, 31)], '#b8b8c4')
        px(img, 34 + k * 4, 23, '#ffffff')
    # 11 dark fill (deep)
    rect(d, 48, 16, 63, 31, p['dark'])
    for _ in range(8):
        px(img, 48 + rnd.randint(0, 15), 16 + rnd.randint(0, 15), p['mortar'])
    return img


def props(o):
    # torch 3 frames 16x32
    fr = []
    for f in range(3):
        im = new(16, 32); d = ImageDraw.Draw(im)
        rect(d, 7, 14, 8, 30, '#5a3a24'); rect(d, 5, 12, 10, 14, '#3a3a44')
        h = [7, 9, 8][f]
        poly(d, [(4, 12), (8, 12 - h), (11, 12)], '#ff6a1a')
        poly(d, [(6, 12), (8 - (f - 1), 12 - h + 3), (10, 12)], '#ffd25a')
        fr.append(outline(im))
    sheet(fr).save(f'{o}/torch.png')
    # banner 16x40 (tinted in-engine via modulate)
    im = new(16, 40); d = ImageDraw.Draw(im)
    rect(d, 0, 0, 15, 1, '#5a3a24')
    poly(d, [(2, 2), (13, 2), (13, 36), (8, 31), (2, 36)], '#ffffff')
    poly(d, [(2, 2), (5, 2), (5, 34), (2, 36)], '#d0d0d0')
    for (a, b_) in [((8, 10), (8, 22)), ((5, 14), (11, 14)), ((6, 20), (10, 20))]:
        line(d, a, b_, '#888888', 1)
    outline(im).save(f'{o}/banner.png')
    # chain 8x16 tile
    im = new(8, 16); d = ImageDraw.Draw(im)
    d.ellipse([2, 0, 5, 7], outline=hexc('#7a7a88')); d.ellipse([2, 8, 5, 15], outline=hexc('#5a5a66'))
    im.save(f'{o}/chain.png')
    # vine 16x16 tile (climbable)
    im = new(16, 16); d = ImageDraw.Draw(im)
    for x0 in (5, 10):
        for y in range(16):
            px(im, x0 + int(1.5 * math.sin(y / 2.5 + x0)), y, '#3a7a2a')
    for (x, y) in [(3, 3), (12, 7), (4, 11), (11, 14)]:
        ell(d, x - 2, y - 1, x + 2, y + 1, '#6ab040'); px(im, x, y, '#a8e050')
    outline(im, '#14280e').save(f'{o}/vine.png')
    # liquids 16x16, 4 frames each (surface + body)
    for nm, c1, c2, c3 in [('water', '#3ab0d0', '#8ae8ff', '#1a6a9a'), ('lava', '#ff6a1a', '#ffd25a', '#b02a10')]:
        fr = []
        for f in range(4):
            im = new(16, 32); d = ImageDraw.Draw(im)
            rect(d, 0, 2, 15, 31, c3 + ('' if nm == 'lava' else ''))
            for x in range(16):
                y = 2 + int(1.5 * math.sin((x + f * 4) / 16 * 2 * math.pi))
                rect(d, x, y, x, 4, c1); px(im, x, y, c2)
            for k in range(3):
                px(im, (k * 5 + f * 3) % 16, 10 + k * 6, c1)
            fr.append(im)
        s = sheet(fr)
        if nm == 'water':  # translucent water
            a = s.split()[3].point(lambda v: int(v * 0.62))
            s.putalpha(a)
        s.save(f'{o}/{nm}.png')
    # checkpoint brazier/anvil 16x24: unlit + 3 lit frames
    fr = []
    for f in range(4):
        im = new(16, 24); d = ImageDraw.Draw(im)
        rect(d, 2, 16, 13, 18, '#5a5a66'); rect(d, 5, 19, 10, 22, '#3a3a44'); rect(d, 3, 22, 12, 23, '#2a2a34')
        rect(d, 1, 14, 14, 15, '#7a7a88')
        if f > 0:
            h = [0, 8, 10, 9][f]
            poly(d, [(3, 14), (7, 14 - h), (8, 14 - h + 2), (12, 14)], '#ff6a1a')
            poly(d, [(5, 14), (8, 14 - h + 4), (10, 14)], '#ffe070')
        fr.append(outline(im))
    sheet(fr).save(f'{o}/checkpoint.png')
    # portal 48x64, 4 frames
    fr = []
    for f in range(4):
        im = new(48, 64); d = ImageDraw.Draw(im)
        for r in range(10, 0, -1):
            c = lerpc('#ffb040', '#3a0a2a', 1 - r / 10)
            ell(d, 24 - r * 2.2, 32 - r * 3, 24 + r * 2.2, 32 + r * 3, c)
        for k in range(6):
            a = f * 0.4 + k * math.pi / 3
            for t in range(10):
                rr = 4 + t * 1.8
                x = 24 + math.cos(a + t * 0.35) * rr * 0.8
                y = 32 + math.sin(a + t * 0.35) * rr * 1.2
                px(im, x, y, '#ffffff' if t < 4 else '#ffd25a')
        # stone frame
        d.arc([0, 0, 47, 63], 180, 360, fill=hexc('#4a4a56'), width=4)
        rect(d, 0, 32, 3, 63, '#4a4a56'); rect(d, 44, 32, 47, 63, '#4a4a56')
        fr.append(outline(im))
    sheet(fr).save(f'{o}/portal.png')
    # fragments (shards) 16x16 * 6 colours, 4 frames shimmer
    cols = {'ember': ('#ff4a2a', '#ffb070'), 'root': ('#4ac040', '#c0ff90'), 'tide': ('#2a90ff', '#a0e0ff'),
            'stone': ('#b0a090', '#f0e8d8'), 'gale': ('#c0c8ff', '#ffffff'), 'forge': ('#ffc020', '#fff4b0')}
    for nm, (c, cl) in cols.items():
        fr = []
        for f in range(4):
            im = new(16, 16); d = ImageDraw.Draw(im)
            poly(d, [(8, 0), (13, 6), (8, 15), (3, 6)], c)
            poly(d, [(8, 0), (8, 15), (3, 6)], shade(c, .75))
            poly(d, [(8, 1), (11, 6), (8, 8)], cl)
            sx = [4, 6, 9, 11][f]
            px(im, sx, 4 + f, '#ffffff')
            fr.append(outline(im))
        sheet(fr).save(f'{o}/shard_{nm}.png')
    # ember spark collectible 10x10, 4 frames
    fr = []
    for f in range(4):
        im = new(10, 10); d = ImageDraw.Draw(im)
        r = [3, 4, 3, 2][f]
        poly(d, [(5, 5 - r - 1), (5 + r, 5), (5, 5 + r + 1), (5 - r, 5)], '#ffb030')
        px(im, 5, 5, '#fff4c0'); px(im, 4, 4, '#ffffff')
        fr.append(outline(im, '#4a1a08'))
    sheet(fr).save(f'{o}/spark.png')
    # heart pickup 12x12
    im = new(12, 12); d = ImageDraw.Draw(im)
    ell(d, 1, 2, 6, 7, '#e83a3a'); ell(d, 5, 2, 10, 7, '#e83a3a'); poly(d, [(1, 5), (10, 5), (6, 10), (5, 10)], '#e83a3a')
    px(im, 3, 3, '#ffffff')
    outline(im).save(f'{o}/heart_pickup.png')
    # signboard 24x24
    im = new(24, 24); d = ImageDraw.Draw(im)
    rect(d, 11, 12, 12, 23, '#5a3a24'); rect(d, 2, 3, 21, 13, '#8a6038'); rect(d, 2, 3, 21, 3, '#b08050')
    for y in (6, 9):
        line(d, (5, y), (18, y), '#4a3020', 1)
    outline(im).save(f'{o}/signboard.png')
    # boss gate 16x64
    im = new(16, 64); d = ImageDraw.Draw(im)
    for x in range(1, 16, 5):
        rect(d, x, 0, x + 2, 63, '#5a5a66'); rect(d, x, 0, x, 63, '#8a8a96')
        poly(d, [(x - 1, 63), (x + 1, 58), (x + 3, 63)], '#8a8a96')
    rect(d, 0, 10, 15, 12, '#3a3a44'); rect(d, 0, 40, 15, 42, '#3a3a44')
    outline(im).save(f'{o}/gate.png')
    # moving platforms 48x10 per region
    for nm, p in T.items():
        im = new(48, 10); d = ImageDraw.Draw(im)
        rect(d, 0, 0, 47, 7, p['light']); rect(d, 0, 0, 47, 1, p['top']); rect(d, 0, 6, 47, 7, p['dark'])
        for x in range(4, 48, 10):
            px(im, x, 4, p['acc'])
        poly(d, [(18, 8), (30, 8), (26, 10), (22, 10)], p['dark'])
        outline(im).save(f'{o}/mplat_{nm}.png')
    # cloud 48x20
    im = new(48, 20); d = ImageDraw.Draw(im)
    for (x, y, r) in [(10, 12, 7), (22, 8, 9), (34, 11, 8), (42, 14, 5)]:
        ell(d, x - r, y - r, x + r, y + r, '#ffffff')
    rect(d, 4, 14, 44, 19, '#ffffff'); rect(d, 4, 17, 44, 19, '#dde4f4')
    im.save(f'{o}/cloud.png')
    # hit slash fx 32x32, 3 frames
    fr = []
    for f in range(3):
        im = new(32, 32); d = ImageDraw.Draw(im)
        a0 = -70 + f * 30
        d.arc([2, 2, 30, 30], a0, a0 + 110, fill=hexc('#fff4c0'), width=3)
        d.arc([5, 5, 27, 27], a0 + 10, a0 + 100, fill=hexc('#ff9a3a'), width=2)
        fr.append(im)
    sheet(fr).save(f'{o}/slash.png')
    # particle dot 4x4
    im = new(4, 4); ell(ImageDraw.Draw(im), 0, 0, 3, 3, '#ffffff'); im.save(f'{o}/dot.png')
    # crate (breakable with shield break) uses tile 9.


def bg_layers(name, o, W=640, H=360):
    rnd = random.Random(7 + len(name))
    def grad(c1, c2):
        im = new(W, H); d = ImageDraw.Draw(im)
        for y in range(H):
            d.line([(0, y), (W, y)], fill=lerpc(c1, c2, y / H))
        return im
    if name == 'ember':
        sky = grad('#1a0c1e', '#a8341c')
        d = ImageDraw.Draw(sky)
        ell(d, 470, 60, 540, 130, '#ff9a5a'); ell(d, 476, 66, 534, 124, '#ffc080')
        for _ in range(60):
            px(sky, rnd.randint(0, W - 1), rnd.randint(0, 120), '#ffd0b0')
        far = new(W, H); d = ImageDraw.Draw(far)
        x = 0
        while x < W:
            w = rnd.randint(30, 70); h = rnd.randint(90, 200)
            rect(d, x, H - h, x + w, H, '#3a1424')
            if rnd.random() < .6:
                poly(d, [(x - 4, H - h), (x + w // 2, H - h - 30), (x + w + 4, H - h)], '#3a1424')
            for _ in range(3):
                wx, wy = x + rnd.randint(5, max(6, w - 8)), H - h + rnd.randint(15, h - 20)
                rect(d, wx, wy, wx + 2, wy + 4, '#ff8a3a')
            x += w + rnd.randint(-5, 20)
        near = new(W, H); d = ImageDraw.Draw(near)
        x = 0
        while x < W:
            w = rnd.randint(40, 80)
            h = rnd.randint(40, 110)
            rect(d, x, H - h, x + w, H, '#1e0a12')
            rect(d, x + w // 2 - 6, H - h - 40, x + w // 2 + 6, H - h, '#1e0a12')  # chimney
            ell(d, x + w // 2 - 10, H - h - 60, x + w // 2 + 10, H - h - 36, '#2a1018')
            x += w + rnd.randint(10, 40)
        for y in range(H - 30, H):
            d.line([(0, y), (W, y)], fill=lerpc('#ff6a1a00', '#ff6a1a90', (y - H + 30) / 30))
    elif name == 'root':
        sky = grad('#0e2414', '#2e5a2a')
        d = ImageDraw.Draw(sky)
        for i in range(6):
            x = 60 + i * 110
            poly(d, [(x, 0), (x + 30, 0), (x + 90, H), (x + 40, H)], (200, 255, 160, 22))
        far = new(W, H); d = ImageDraw.Draw(far)
        for i in range(9):
            x = i * 75 + rnd.randint(-10, 10)
            rect(d, x, 0, x + 18, H, '#18301a')
            ell(d, x - 40, -40, x + 60, 80, '#1a3a1c')
        rect(d, 0, H - 70, W, H, '#14281a')
        for i in range(3):
            x = 80 + i * 220
            d.arc([x, H - 200, x + 120, H - 40], 180, 360, fill=hexc('#24402a'), width=10)
        near = new(W, H); d = ImageDraw.Draw(near)
        for i in range(14):
            x = rnd.randint(0, W)
            l = rnd.randint(40, 160)
            for y in range(l):
                px(near, x + int(2 * math.sin(y / 9)), y, '#2e6a24')
                if y % 9 == 0:
                    ell(d, x - 3, y - 1, x + 3, y + 2, '#3e8a2e')
        for i in range(20):
            x = rnd.randint(0, W)
            ell(d, x - 30, H - 30, x + 30, H + 20, '#0e1e10')
    elif name == 'tide':
        sky = grad('#0a3a5a', '#06121e')
        d = ImageDraw.Draw(sky)
        for i in range(7):
            x = 30 + i * 95
            poly(d, [(x, 0), (x + 20, 0), (x + 70, H), (x + 30, H)], (180, 240, 255, 20))
        far = new(W, H); d = ImageDraw.Draw(far)
        for i in range(8):
            x = i * 85 + rnd.randint(0, 20)
            h = rnd.randint(120, 260)
            rect(d, x, H - h, x + 22, H, '#0e3044')
            rect(d, x - 4, H - h, x + 26, H - h + 8, '#0e3044')
            if rnd.random() < .5:
                d.arc([x, H - h - 20, x + 85, H - h + 60], 180, 360, fill=hexc('#0e3044'), width=8)
        near = new(W, H); d = ImageDraw.Draw(near)
        for i in range(18):
            x = rnd.randint(0, W); l = rnd.randint(40, 140)
            for y in range(l):
                px(near, x + int(3 * math.sin(y / 8 + i)), H - y, '#1a6a5a'); px(near, x + 1 + int(3 * math.sin(y / 8 + i)), H - y, '#1a6a5a')
        for i in range(40):
            x, y = rnd.randint(0, W), rnd.randint(0, H)
            d.ellipse([x, y, x + 3, y + 3], outline=(160, 230, 255, 110))
    elif name == 'stone':
        sky = grad('#3a4a5e', '#a8b0b8')
        far = new(W, H); d = ImageDraw.Draw(far)
        pts = [(0, H)]
        x = 0
        while x <= W:
            pts.append((x, H - rnd.randint(140, 250))); x += rnd.randint(40, 90)
        pts.append((W, H - 180)); pts.append((W, H))
        poly(d, pts, '#5a6474')
        for p_ in pts[1:-2]:
            poly(d, [(p_[0] - 12, p_[1] + 18), p_, (p_[0] + 12, p_[1] + 18)], '#d8dce4')
        near = new(W, H); d = ImageDraw.Draw(near)
        pts = [(0, H)]
        x = 0
        while x <= W:
            pts.append((x, H - rnd.randint(60, 130))); x += rnd.randint(30, 60)
        pts.append((W, H - 90)); pts.append((W, H))
        poly(d, pts, '#3a3e48')
        for i in range(3):
            x = 60 + i * 210
            rect(d, x, H - 190, x + 14, H, '#30343c'); rect(d, x + 60, H - 160, x + 74, H, '#30343c')
            d.arc([x, H - 230, x + 74, H - 150], 180, 360, fill=hexc('#30343c'), width=12)
    elif name == 'gale':
        sky = grad('#3a7ad0', '#c8e4ff')
        d = ImageDraw.Draw(sky)
        ell(d, 90, 40, 140, 90, '#fff8d0')
        far = new(W, H); d = ImageDraw.Draw(far)
        for i in range(5):
            x = 40 + i * 130 + rnd.randint(-20, 20); y = rnd.randint(110, 220); w = rnd.randint(40, 80)
            poly(d, [(x, y), (x + w, y), (x + w * 0.6, y + 50), (x + w * 0.4, y + 60)], '#6a7aa0')
            rect(d, x, y - 4, x + w, y + 2, '#8ac070')
            if i % 2 == 0:
                rect(d, x + w // 3, y - 30, x + w // 3 + 10, y - 4, '#8a94b4')
                poly(d, [(x + w // 3 - 3, y - 30), (x + w // 3 + 5, y - 42), (x + w // 3 + 13, y - 30)], '#8a94b4')
        near = new(W, H); d = ImageDraw.Draw(near)
        for i in range(10):
            x = rnd.randint(-40, W); y = rnd.randint(200, 340); r = rnd.randint(20, 45)
            for k in range(4):
                ell(d, x + k * r * 0.7 - r, y - r + (k % 2) * 6, x + k * r * 0.7 + r, y + r, (255, 255, 255, 220))
        for i in range(8):
            y = rnd.randint(20, 300); x = rnd.randint(0, W)
            line(d, (x, y), (x + rnd.randint(30, 80), y), (255, 255, 255, 120), 1)
    else:  # forge-heart throne room
        sky = grad('#12060a', '#4a1418')
        d = ImageDraw.Draw(sky)
        ell(d, 250, 40, 390, 180, '#5a1a1a'); ell(d, 280, 70, 360, 150, '#8a3a20')
        far = new(W, H); d = ImageDraw.Draw(far)
        for i in range(7):
            x = i * 100 + 20
            rect(d, x, 0, x + 30, H, '#24090e'); rect(d, x - 6, 40, x + 36, 50, '#2e0e14')
            for k in range(4):
                rect(d, x + 13, 80 + k * 60, x + 16, 90 + k * 60, '#c89020')
        near = new(W, H); d = ImageDraw.Draw(near)
        for i in range(5):
            x = i * 150 + 40
            poly(d, [(x, 0), (x + 30, 0), (x + 30, 120), (x + 15, 105), (x, 120)], '#6a1010')
            poly(d, [(x + 15, 30), (x + 22, 52), (x + 15, 74), (x + 8, 52)], (255, 208, 64, 255))
            poly(d, [(x + 15, 40), (x + 18, 52), (x + 15, 64), (x + 12, 52)], (106, 16, 16, 255))
        for y in range(H - 40, H):
            d.line([(0, y), (W, y)], fill=lerpc('#ff401000', '#ff401060', (y - H + 40) / 40))
    sky.save(f'{o}/bg_{name}_0.png'); far.save(f'{o}/bg_{name}_1.png'); near.save(f'{o}/bg_{name}_2.png')


def ui(o):
    # hearts 10x9 full/empty
    for nm, c in [('heart_full', '#e83a3a'), ('heart_empty', '#3a2a34')]:
        im = new(11, 10); d = ImageDraw.Draw(im)
        ell(d, 1, 1, 5, 5, c); ell(d, 5, 1, 9, 5, c); poly(d, [(1, 4), (9, 4), (5, 8)], c)
        if nm == 'heart_full':
            px(im, 3, 2, '#ffffff'); px(im, 2, 3, '#ffb0b0')
        outline(im).save(f'{o}/{nm}.png')
    # ability icons 20x20
    def icon(nm, fn):
        im = new(20, 20); d = ImageDraw.Draw(im)
        fn(d, im)
        outline(im).save(f'{o}/icon_{nm}.png')
    icon('dash', lambda d, im: (line(d, (3, 6), (12, 6), '#ffffff', 2), line(d, (1, 10), (14, 10), '#ffd25a', 2), line(d, (4, 14), (12, 14), '#ffffff', 2), poly(d, [(13, 4), (19, 10), (13, 16)], '#ffd25a')))
    icon('firestrike', lambda d, im: (line(d, (4, 17), (12, 6), '#8a5a30', 2), poly(d, [(8, 2), (17, 5), (15, 11), (6, 8)], '#9a9aaa'), poly(d, [(11, 9), (17, 13), (13, 19), (10, 14)], '#ff7a2a'), px(im, 13, 14, '#ffe070')))
    icon('climb', lambda d, im: ([px(im, 6 + int(2 * math.sin(y / 2.5)), y, '#5ab040') for y in range(1, 19)], [px(im, 13 + int(2 * math.sin(y / 2.5 + 1)), y, '#5ab040') for y in range(1, 19)], ell(d, 2, 4, 8, 8, '#a8e050'), ell(d, 11, 11, 17, 15, '#a8e050')))
    icon('swim', lambda d, im: [d.line([(2 + x, 5 + k * 5 + int(2 * math.sin(x / 2.5))) for x in range(16)], fill=hexc('#7ae0ff'), width=2) for k in range(3)])
    icon('shieldbreak', lambda d, im: (poly(d, [(3, 2), (17, 2), (17, 10), (10, 18), (3, 10)], '#b0b0bc'), poly(d, [(5, 4), (15, 4), (15, 10), (10, 15), (5, 10)], '#6a6a78'), line(d, (8, 3), (11, 9), '#ffffff', 1), line(d, (11, 9), (9, 15), '#ffffff', 1)))
    icon('windgust', lambda d, im: (d.arc([2, 2, 18, 18], 0, 300, fill=hexc('#e8f4ff'), width=2), d.arc([6, 6, 14, 14], 90, 380, fill=hexc('#a8c8ff'), width=2), px(im, 10, 10, '#ffffff')))
    icon('all', lambda d, im: [ell(d, 10 + 6 * math.cos(i * 1.2566) - 3, 10 + 6 * math.sin(i * 1.2566) - 3, 10 + 6 * math.cos(i * 1.2566) + 3, 10 + 6 * math.sin(i * 1.2566) + 3, c) for i, c in enumerate(['#ff7a2a', '#a8e050', '#5ae0f0', '#e0c890', '#e8f4ff'])])
    icon('hammer', lambda d, im: (line(d, (5, 18), (12, 8), '#8a5a30', 2), poly(d, [(7, 2), (18, 7), (15, 13), (4, 8)], '#9a9aaa'), line(d, (7, 2), (18, 7), '#d0d0dc', 1)))
    icon('lock', lambda d, im: (d.arc([5, 2, 15, 12], 180, 360, fill=hexc('#8a8a96'), width=2), rect(d, 4, 8, 16, 17, '#6a6a78'), px(im, 10, 12, '#140c18')))
    # trophy / star / medal
    im = new(16, 16); d = ImageDraw.Draw(im)
    pts = []
    for i in range(10):
        r = 7 if i % 2 == 0 else 3
        a = -math.pi / 2 + i * math.pi / 5
        pts.append((8 + r * math.cos(a), 8 + r * math.sin(a)))
    poly(d, pts, '#ffd040'); outline(im).save(f'{o}/star_full.png')
    im2 = new(16, 16); poly(ImageDraw.Draw(im2), pts, '#3a3040'); outline(im2).save(f'{o}/star_empty.png')
    im = new(24, 24); d = ImageDraw.Draw(im)
    rect(d, 6, 2, 17, 4, '#ffd040'); poly(d, [(6, 4), (17, 4), (15, 12), (8, 12)], '#ffd040')
    d.arc([1, 3, 9, 11], 90, 270, fill=hexc('#ffd040'), width=2); d.arc([14, 3, 22, 11], 270, 450, fill=hexc('#ffd040'), width=2)
    rect(d, 10, 12, 13, 17, '#d0a020'); rect(d, 6, 18, 17, 21, '#8a5a20'); px(im, 9, 6, '#ffffff')
    outline(im).save(f'{o}/trophy.png')
    im2 = im.copy(); px_ = im2.load()
    for y in range(24):
        for x in range(24):
            r, g, b, a = px_[x, y]
            if a:
                v = int((r + g + b) / 3 * 0.35)
                px_[x, y] = (v, v, v + 8, a)
    im2.save(f'{o}/trophy_locked.png')


def logo(o, fontpath):
    from PIL import ImageFont, ImageFilter
    W, H = 420, 110
    im = new(W, H)
    f = ImageFont.truetype(fontpath, 64)
    m = new(W, H); d = ImageDraw.Draw(m)
    d.text((14, 6), 'ASHEN', font=f, fill=(255, 255, 255, 255))
    vx = 14 + d.textlength('ASHEN', font=f) + 16
    d.text((vx + 50, 6), 'OW', font=f, fill=(255, 255, 255, 255))
    # gradient fill
    g = new(W, H); gd = ImageDraw.Draw(g)
    for y in range(H):
        gd.line([(0, y), (W, y)], fill=lerpc('#f4ece0', '#a89a90', y / 80))
    im.paste(g, (0, 0), m)
    # V as flaming sword shape
    sd = ImageDraw.Draw(im)
    poly(sd, [(vx - 2, 16), (vx + 8, 16), (vx + 22, 60), (vx + 36, 16), (vx + 46, 16), (vx + 24, 72), (vx + 20, 72)], '#d02a1a')
    poly(sd, [(vx + 4, 18), (vx + 8, 18), (vx + 22, 58), (vx + 21, 64)], '#ff8a4a')
    line(sd, (vx + 22, 72), (vx + 22, 86), '#d8a840', 3)
    line(sd, (vx + 12, 74), (vx + 32, 74), '#d8a840', 3)
    # glow
    glow = im.filter(ImageFilter.GaussianBlur(4))
    a = glow.split()[3].point(lambda v: int(v * .6))
    gl = Image.new('RGBA', im.size, (255, 90, 30, 0)); gl.putalpha(a)
    out = new(W, H); out.alpha_composite(gl); out.alpha_composite(outline(im, '#1a0a0a'))
    out.crop((0, 0, W, 96)).save(f'{o}/logo.png')


if __name__ == '__main__':
    import sys
    o = sys.argv[1]
    for n in T:
        tileset(n).save(f'{o}/tiles_{n}.png')
        bg_layers(n, o)
    props(o); ui(o)
    logo(o, sys.argv[2])
    # preview
    prev = Image.new('RGBA', (640 * 3, 360 * 2), (0, 0, 0, 255))
    for i, n in enumerate(T):
        c = Image.open(f'{o}/bg_{n}_0.png')
        c.alpha_composite(Image.open(f'{o}/bg_{n}_1.png')); c.alpha_composite(Image.open(f'{o}/bg_{n}_2.png'))
        t = Image.open(f'{o}/tiles_{n}.png')
        c.alpha_composite(scale(t, 2), (20, 280))
        prev.alpha_composite(c, ((i % 3) * 640, (i // 3) * 360))
    prev.resize((1280, 480)).save(f'{o}/_preview_bg.png')
