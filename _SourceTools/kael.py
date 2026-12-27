from pix import *
import math

OUT = '#140c18'
C = dict(skin='#e9b48c', skin_d='#b87a5a', hair='#2b2030', hair_l='#4a3a52',
         scarf='#c0302c', scarf_d='#7a1c1c', scarf_l='#e85a44',
         tunic='#5c3b2b', tunic_l='#7d5640', belt='#2e1d14', buckle='#d8a840',
         pants='#3b3550', pants_d='#2a2540', boot='#2a1a14',
         handle='#6b4528', head='#8d8d9c', head_l='#c8c8d4', head_d='#55556a', glow='#ff9a3a')


def hammer(d, hand, ang, glow=False):
    a = math.radians(ang)
    L = 9
    ex, ey = hand[0] + math.cos(a) * L, hand[1] + math.sin(a) * L
    line(d, hand, (ex, ey), C['handle'], 2)
    # head perpendicular to handle
    px_, py_ = -math.sin(a), math.cos(a)
    hw, hd = 3.5, 2.5
    pts = []
    for s1, s2 in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
        pts.append((ex + px_ * hw * s1 + math.cos(a) * hd * s2, ey + py_ * hw * s1 + math.sin(a) * hd * s2))
    poly(d, pts, C['head'])
    # highlight edge
    line(d, pts[0], pts[1], C['head_l'], 1)
    if glow:
        line(d, pts[2], pts[3], C['glow'], 1)


def leg(d, hip, knee, foot, col):
    line(d, hip, knee, col, 2)
    line(d, knee, foot, col, 2)
    rect(d, foot[0] - 1, foot[1] - 1, foot[0] + 2, foot[1] + 1, C['boot'])


def arm(d, sh, el, hand, col):
    line(d, sh, el, col, 2)
    line(d, el, hand, col, 2)
    rect(d, hand[0] - 1, hand[1] - 1, hand[0], hand[1], C['skin'])


def kael(p):
    img = new(32, 32)
    d = ImageDraw.Draw(img)
    bx, by = p.get('bx', 0), p.get('by', 0)
    hx, hy = p.get('hx', 0), p.get('hy', 0)  # head offset relative body
    # scarf tail
    tail = [(13 + bx, 13 + by)] + [(x + bx, y + by) for x, y in p['scarf']]
    for i in range(len(tail) - 1):
        line(d, tail[i], tail[i + 1], C['scarf'] if i % 2 == 0 else C['scarf_d'], 2)
    # back leg
    bl = p['bleg']
    leg(d, bl[0], bl[1], bl[2], C['pants_d'])
    # back arm
    ba = p.get('barm', ((14 + bx, 14 + by), (13 + bx, 17 + by), (13 + bx, 19 + by)))
    arm(d, ba[0], ba[1], ba[2], shade(C['tunic'], 0.75))
    # torso
    rect(d, 13 + bx, 12 + by, 18 + bx, 20 + by, C['tunic'])
    rect(d, 17 + bx, 13 + by, 18 + bx, 18 + by, C['tunic_l'])
    rect(d, 13 + bx, 19 + by, 18 + bx, 19 + by, C['belt'])
    px(img, 17 + bx, 19 + by, C['buckle'])
    # head
    X, Y = 12 + bx + hx, 4 + by + hy
    rect(d, X + 1, Y + 1, X + 7, Y + 7, C['skin'])
    rect(d, X + 1, Y + 6, X + 3, Y + 7, C['skin_d'])
    # hair: top mass + spikes + back
    rect(d, X, Y - 1, X + 7, Y + 2, C['hair'])
    rect(d, X - 1, Y + 1, X + 2, Y + 6, C['hair'])
    for sx, sy in [(X - 2, Y), (X + 1, Y - 2), (X + 4, Y - 2), (X + 7, Y - 1), (X + 8, Y + 1), (X - 2, Y + 3)]:
        px(img, sx, sy, C['hair'])
    px(img, X + 3, Y - 1, C['hair_l']); px(img, X + 5, Y, C['hair_l'])
    rect(d, X + 6, Y + 2, X + 7, Y + 2, C['hair'])  # fringe
    # eye + brow
    px(img, X + 6, Y + 4, OUT); px(img, X + 6, Y + 3, C['hair'])
    px(img, X + 7, Y + 6, C['skin_d'])
    # scarf neck wrap
    rect(d, 12 + bx, 11 + by, 18 + bx, 13 + by, C['scarf'])
    rect(d, 12 + bx, 13 + by, 17 + bx, 13 + by, C['scarf_d'])
    px(img, 16 + bx, 11 + by, C['scarf_l'])
    # front leg
    fl = p['fleg']
    leg(d, fl[0], fl[1], fl[2], C['pants'])
    # hammer behind front arm
    fa = p['farm']
    if p.get('hammer') is not None:
        hammer(d, fa[2], p['hammer'], p.get('glow', False))
    arm(d, fa[0], fa[1], fa[2], C['tunic_l'])
    img = outline(img, OUT)
    return img


def L(hipx, kx, ky, fx, fy, bx=0, by=0):
    return ((hipx + bx, 20 + by), (kx + bx, ky + by), (fx + bx, fy + by))


def poses():
    P = {}
    sc_idle = [(10, 15), (8, 18), (7, 20)]
    P['idle'] = []
    for i in range(4):
        b = 1 if i in (1, 2) else 0
        P['idle'].append(dict(by=b, bleg=L(15, 14, 25, 14, 29), fleg=L(17, 18, 25, 18, 29),
                              farm=((17, 14 + b), (18, 17 + b), (20, 19 + b)), hammer=95,
                              scarf=[(10, 15 + b), (8, 17 + b + (i % 2)), (6, 19 + b)]))
    P['run'] = []
    for i in range(6):
        t = i / 6 * 2 * math.pi
        b = -1 if i % 3 == 0 else 0
        f1 = (16 + 5 * math.cos(t), 29 - max(0, 2.5 * math.sin(t)))
        f2 = (16 - 5 * math.cos(t), 29 - max(0, -2.5 * math.sin(t)))
        k1 = ((16 + f1[0]) / 2 + 1.5, 25 - (1 if math.sin(t) > 0 else 0))
        k2 = ((16 + f2[0]) / 2 + 1.5, 25 - (1 if math.sin(t) < 0 else 0))
        sw = math.cos(t)
        P['run'].append(dict(bx=1, by=b,
                             bleg=((15 + 1, 20 + b), k2, f2), fleg=((17 + 1, 20 + b), k1, f1),
                             farm=((18, 14 + b), (18 - 2 * sw, 17 + b), (19 - 3 * sw, 19 + b)), hammer=110 - 30 * sw,
                             barm=((15, 14 + b), (14 + 2 * sw, 17 + b), (14 + 3 * sw, 19 + b)),
                             scarf=[(8, 13 + b), (5, 14 + b + (i % 2)), (2, 13 + b)]))
    P['jump'] = [dict(by=-1, bleg=L(15, 13, 23, 13, 27, 0, -1), fleg=L(17, 20, 22, 19, 26, 0, -1),
                      farm=((17, 13), (19, 10), (21, 8)), hammer=-120, scarf=[(10, 17), (8, 21), (7, 24)])]
    P['fall'] = [dict(bleg=L(15, 13, 25, 12, 29), fleg=L(17, 19, 25, 20, 29),
                      farm=((17, 14), (20, 13), (22, 12)), hammer=-60,
                      barm=((14, 14), (11, 12), (10, 10)), scarf=[(10, 9), (8, 6), (7, 3)])]
    P['attack'] = [
        dict(bx=-1, bleg=L(15, 13, 25, 12, 29), fleg=L(17, 19, 25, 20, 29),
             farm=((16, 13), (14, 10), (13, 7)), hammer=-150, scarf=[(9, 15), (7, 17), (5, 19)]),
        dict(bx=0, bleg=L(15, 13, 25, 12, 29), fleg=L(17, 20, 25, 21, 29),
             farm=((17, 13), (19, 10), (21, 8)), hammer=-50, glow=True, scarf=[(9, 14), (6, 15), (4, 15)]),
        dict(bx=1, by=1, bleg=L(15, 12, 25, 11, 29), fleg=L(17, 21, 25, 22, 29),
             farm=((18, 14), (21, 15), (23, 17)), hammer=40, glow=True, scarf=[(8, 13), (5, 12), (2, 12)]),
    ]
    P['dash'] = [dict(bx=2, by=1, hx=1, bleg=((16, 21), (12, 24), (8, 26)), fleg=((18, 21), (21, 24), (19, 28)),
                      farm=((19, 14), (22, 15), (24, 16)), hammer=10, glow=True,
                      scarf=[(6, 13), (2, 13), (0, 12)])]
    P['climb'] = []
    for i in range(2):
        s = 1 if i == 0 else -1
        P['climb'].append(dict(bleg=L(15, 14, 24 - s, 14, 27 - s), fleg=L(17, 19, 24 + s, 18, 28 + s),
                               farm=((17, 13), (19, 9 + s), (20, 5 + s)), hammer=None,
                               barm=((14, 13), (15, 9 - s), (16, 5 - s)), scarf=[(10, 15), (9, 18), (9, 21)]))
    P['swim'] = []
    for i in range(2):
        s = 1 if i == 0 else -1
        P['swim'].append(dict(bleg=((15, 20), (12, 22 + s), (9, 23 + 2 * s)), fleg=((17, 20), (13, 21 - s), (10, 21 - 2 * s)),
                              farm=((17, 13), (21, 12 + s), (24, 12 + s)), hammer=None,
                              barm=((14, 14), (18, 16 - s), (21, 17 - s)), scarf=[(10, 12), (7, 11 + s), (4, 12)]))
    P['glide'] = [dict(bleg=L(15, 14, 25, 13, 28), fleg=L(17, 18, 25, 18, 28),
                       farm=((17, 13), (21, 9), (25, 8)), hammer=None,
                       barm=((14, 13), (10, 9), (6, 8)), scarf=[(10, 8), (14, 5), (19, 6)])]
    P['hurt'] = [dict(bx=-2, hx=-1, bleg=L(15, 14, 25, 13, 29), fleg=L(17, 19, 25, 20, 29),
                      farm=((16, 14), (19, 12), (21, 10)), hammer=-80, scarf=[(10, 11), (8, 9), (6, 8)])]
    return P


def build(outdir):
    P = poses()
    order = ['idle', 'run', 'jump', 'fall', 'attack', 'dash', 'climb', 'swim', 'glide', 'hurt']
    frames = {}
    for k in order:
        fr = [kael(p) for p in P[k]]
        if k == 'swim':
            fr = [f.rotate(-35, resample=Image.NEAREST, center=(16, 18)) for f in fr]
        frames[k] = fr
        sheet(fr).save(f'{outdir}/kael_{k}.png')
    return frames


def portrait():
    """64x64 dialogue portrait in the same palette."""
    img = new(64, 64)
    d = ImageDraw.Draw(img)
    # shoulders / armour
    poly(d, [(6, 64), (14, 46), (50, 46), (58, 64)], C['tunic'])
    poly(d, [(10, 64), (16, 50), (30, 50), (28, 64)], C['tunic_l'])
    rect(d, 40, 50, 52, 64, '#4a4a58'); rect(d, 42, 52, 50, 54, '#7a7a8a')
    # scarf
    poly(d, [(14, 46), (22, 40), (44, 40), (52, 47), (46, 54), (20, 54)], C['scarf'])
    poly(d, [(18, 50), (44, 50), (40, 54), (22, 54)], C['scarf_d'])
    line(d, (24, 43), (40, 43), C['scarf_l'], 1)
    # neck + face
    rect(d, 26, 34, 38, 42, C['skin_d'])
    poly(d, [(18, 14), (46, 14), (46, 32), (40, 40), (24, 40), (18, 32)], C['skin'])
    poly(d, [(18, 24), (22, 24), (24, 38), (18, 32)], C['skin_d'])
    # hair
    poly(d, [(14, 26), (12, 14), (18, 6), (28, 2), (40, 3), (50, 10), (52, 22), (48, 18), (46, 12), (38, 14), (34, 9),
             (30, 15), (24, 11), (20, 18), (18, 28)], C['hair'])
    for a, b, c_ in [((28, 2), (24, -2), (32, 3)), ((40, 3), (44, -1), (46, 6)), ((12, 14), (8, 10), (16, 9)),
                     ((50, 10), (55, 12), (52, 18))]:
        poly(d, [a, b, c_], C['hair'])
    line(d, (26, 6), (36, 5), C['hair_l'], 1); line(d, (40, 8), (46, 12), C['hair_l'], 1)
    # eyes + brows (determined look)
    rect(d, 25, 22, 29, 23, C['hair']); rect(d, 36, 22, 41, 23, C['hair'])
    rect(d, 26, 25, 29, 27, '#f4ece4'); rect(d, 37, 25, 40, 27, '#f4ece4')
    rect(d, 28, 25, 29, 27, '#5a3a24'); rect(d, 39, 25, 40, 27, '#5a3a24')
    px(img, 29, 25, OUT); px(img, 40, 25, OUT)
    # nose + mouth + soot mark
    line(d, (34, 27), (35, 31), C['skin_d'], 1); px(img, 33, 31, C['skin_d'])
    line(d, (30, 35), (37, 35), '#8a4a3a', 1)
    rect(d, 41, 30, 43, 31, '#7a6a6a')
    img = outline(img, OUT)
    return img


def avatar(p):
    """16x16 HUD avatar cropped from the portrait."""
    return p.crop((10, 0, 56, 46)).resize((16, 16), Image.NEAREST)


if __name__ == '__main__':
    import sys
    o = sys.argv[1]
    fr = build(o)
    p = portrait(); p.save(f'{o}/kael_portrait.png')
    prev = new(32 * 8, 32 * 3)
    allf = sum(fr.values(), [])
    for i, f in enumerate(allf):
        prev.paste(f, ((i % 8) * 32, (i // 8) * 32), f)
    bg = Image.new('RGBA', prev.size, (60, 50, 70, 255)); bg.alpha_composite(prev)
    scale(bg, 5).save(f'{o}/_preview_kael.png')
    scale(p, 4).save(f'{o}/_preview_portrait.png')
