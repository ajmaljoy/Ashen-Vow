from pix import *
import math

OUT = '#140c18'
REG = {
    'ember': dict(armor='#4a3a3e', armor_l='#6e5a5c', cloth='#7a2e1e', acc='#ff8a2a', acc2='#ffd25a', fur='#3a2a2a', skin='#5a4038'),
    'root': dict(armor='#3e5a2a', armor_l='#5e8240', cloth='#5a3a20', acc='#a8e050', acc2='#e0ff90', fur='#6a4a2a', skin='#7a5a3a'),
    'tide': dict(armor='#2a4e62', armor_l='#3e7088', cloth='#1e3a48', acc='#5ae0f0', acc2='#c0fbff', fur='#2a5a6a', skin='#5a8a8a'),
    'stone': dict(armor='#5e5e68', armor_l='#8a8a94', cloth='#4a4038', acc='#e0c890', acc2='#fff0c8', fur='#5a4a40', skin='#7a6a5a'),
    'gale': dict(armor='#4e5e90', armor_l='#7488c0', cloth='#d8dcf0', acc='#e8f4ff', acc2='#ffffff', fur='#8a8ab0', skin='#a0a0c0'),
    'forge': dict(armor='#2a1a20', armor_l='#4a2e36', cloth='#5a1010', acc='#ffd040', acc2='#fff6b0', fur='#3a1a1a', skin='#4a2a2a'),
}


def soldier(pal, phase, attack=0, shield=False):
    img = new(32, 32); d = ImageDraw.Draw(img)
    s = math.sin(phase * math.pi / 2)
    b = 1 if phase % 2 else 0
    # legs
    line(d, (14, 21), (14 - 3 * s, 29), shade(pal['armor'], .7), 3)
    line(d, (18, 21), (18 + 3 * s, 29), pal['armor'], 3)
    # cape
    poly(d, [(12, 12 + b), (17, 12 + b), (13, 24 + b), (8, 23 + b)], pal['cloth'])
    # body
    rect(d, 11, 11 + b, 20, 21 + b, pal['armor'])
    rect(d, 17, 12 + b, 19, 19 + b, pal['armor_l'])
    rect(d, 11, 19 + b, 20, 20 + b, shade(pal['armor'], .6))
    # helmet
    rect(d, 11, 3 + b, 20, 11 + b, pal['armor'])
    rect(d, 12, 2 + b, 19, 3 + b, pal['armor_l'])
    rect(d, 15, 6 + b, 20, 7 + b, OUT)
    px(img, 18, 6 + b, pal['acc']); px(img, 19, 6 + b, pal['acc2'])
    poly(d, [(14, 2 + b), (16, -1 + b + 1), (17, 2 + b)], pal['acc'])  # plume
    # weapon arm
    if attack == 0:
        line(d, (17, 13 + b), (21, 18 + b), pal['armor_l'], 2)
        line(d, (22, 6 + b), (22, 26 + b), '#5a4030', 1)
        poly(d, [(20, 6 + b), (25, 4 + b), (25, 10 + b), (22, 9 + b)], pal['armor_l'])
    elif attack == 1:
        line(d, (17, 13), (20, 8), pal['armor_l'], 2)
        line(d, (17, 0), (25, 14), '#5a4030', 1)
        poly(d, [(15, 0), (20, -1), (21, 4), (17, 4)], pal['armor_l'])
    else:
        line(d, (17, 13), (24, 15), pal['armor_l'], 2)
        line(d, (20, 12), (31, 18), '#5a4030', 1)
        poly(d, [(27, 14), (31, 13), (31, 21), (28, 19)], pal['armor_l'])
        line(d, (26, 22), (31, 24), pal['acc'], 1)
    if shield:
        rect(d, 20, 9 + b, 25, 25 + b, pal['armor_l'])
        rect(d, 21, 10 + b, 24, 24 + b, pal['armor'])
        line(d, (22, 12 + b), (22, 22 + b), pal['acc'], 1)
        px(img, 22, 17 + b, pal['acc2'])
    return outline(img)


def thrower(pal, phase):
    img = new(32, 32); d = ImageDraw.Draw(img)
    # robe
    poly(d, [(11, 10), (20, 10), (23, 29), (8, 29)], pal['cloth'])
    poly(d, [(16, 10), (20, 10), (23, 29), (18, 29)], shade(pal['cloth'], 1.25))
    rect(d, 9, 27, 22, 29, shade(pal['cloth'], .7))
    # hood
    ell(d, 10, 2, 21, 13, pal['armor'])
    ell(d, 14, 5, 21, 11, OUT)
    px(img, 18, 8, pal['acc']); px(img, 20, 8, pal['acc'])
    # belt + pouch
    rect(d, 10, 18, 21, 19, '#3a2418'); rect(d, 11, 19, 13, 22, '#5a3a24')
    # throwing arm
    if phase == 0:
        line(d, (17, 12), (21, 18), pal['armor'], 2)
        ell(d, 20, 17, 24, 21, pal['acc'])
    elif phase == 1:
        line(d, (16, 12), (13, 6), pal['armor'], 2)
        ell(d, 10, 2, 15, 7, pal['acc']); px(img, 12, 4, pal['acc2'])
    else:
        line(d, (17, 12), (24, 9), pal['armor'], 2)
    return outline(img)


def beast(pal, kind, phase):
    img = new(32, 32); d = ImageDraw.Draw(img)
    s = math.sin(phase * math.pi / 2)
    c = math.cos(phase * math.pi / 2)
    body = pal['fur']
    by = 16 + (1 if phase % 2 else 0)
    # legs
    for x0, sg, col in [(8, 1, shade(body, .7)), (22, -1, shade(body, .7)), (10, -1, body), (24, 1, body)]:
        line(d, (x0, by + 5), (x0 + 3 * s * sg, 29), col, 2)
    # torso
    ell(d, 5, by - 3, 27, by + 7, body)
    ell(d, 8, by - 3, 25, by + 2, shade(body, 1.3))
    # head
    ell(d, 22, by - 7, 31, by + 1, body)
    rect(d, 28, by - 3, 31, by, shade(body, 1.2))
    px(img, 27, by - 4, pal['acc']); px(img, 28, by - 4, pal['acc2'])
    # tail
    line(d, (6, by), (1, by - 4 + c), body, 2)
    if kind == 'hound':  # ember: cinder mane
        for i in range(5):
            px(img, 10 + i * 3, by - 4 - (i % 2), pal['acc'])
        line(d, (1, by - 4 + c), (0, by - 6), pal['acc'], 1)
    elif kind == 'stag':  # root: antlers
        line(d, (25, by - 7), (22, by - 13), '#d8c8a0', 1); line(d, (23, by - 10), (20, by - 11), '#d8c8a0', 1)
        line(d, (27, by - 7), (29, by - 13), '#d8c8a0', 1); line(d, (28, by - 10), (31, by - 11), '#d8c8a0', 1)
        for i in range(3):
            px(img, 12 + i * 4, by - 4, pal['acc'])
    elif kind == 'boar':  # stone: tusks + rock plates
        line(d, (29, by), (31, by - 3), '#f0e8d0', 1)
        for i in range(4):
            rect(d, 9 + i * 4, by - 5, 11 + i * 4, by - 3, pal['armor_l'])
    else:  # wolf (forge/elite)
        poly(d, [(24, by - 7), (25, by - 11), (27, by - 7)], body)
        for i in range(5):
            px(img, 10 + i * 3, by - 4, pal['acc'])
    return outline(img)


def flyer(pal, kind, phase):
    img = new(32, 32); d = ImageDraw.Draw(img)
    if kind == 'eel':
        for i in range(12):
            x = 4 + i * 2
            y = 16 + 3 * math.sin(i * 0.7 + phase * 2)
            ell(d, x - 2, y - 2, x + 2, y + 2, pal['fur'] if i < 11 else shade(pal['fur'], 1.3))
        px(img, 27, int(15 + 3 * math.sin(11 * 0.7 + phase * 2)), pal['acc2'])
        for i in range(0, 10, 3):
            px(img, 6 + i * 2, int(13 + 3 * math.sin(i * 0.7 + phase * 2)), pal['acc'])
        return outline(img)
    wy = [-8, 0, 6][phase % 3]
    body = pal['fur'] if kind != 'wisp' else pal['acc']
    # wings
    poly(d, [(14, 15), (2, 15 + wy), (8, 18 + wy // 2), (14, 19)], shade(body, .8))
    poly(d, [(18, 15), (30, 15 + wy), (24, 18 + wy // 2), (18, 19)], body)
    ell(d, 11, 12, 21, 22, body)
    ell(d, 18, 10, 25, 17, shade(body, 1.2))
    px(img, 22, 13, OUT); px(img, 23, 13, pal['acc2'] if kind != 'wisp' else '#ffffff')
    poly(d, [(25, 13), (28, 14), (25, 15)], pal['acc'])  # beak
    line(d, (12, 21), (8, 25), body, 1)
    if kind == 'wisp':
        for i in range(4):
            px(img, 9 - i, 18 + (i % 2) * 2 - phase, pal['acc2'])
    return outline(img)


def projectile(col, col2, kind, phase):
    img = new(16, 16); d = ImageDraw.Draw(img)
    if kind == 'rock':
        poly(d, [(5, 4), (11, 3), (13, 8), (10, 13), (4, 12), (3, 7)], col)
        px(img, 6, 6, col2); px(img, 7, 5, col2)
        return outline(img)
    if kind == 'thorn':
        poly(d, [(2, 7), (13, 6), (15, 8), (13, 10), (2, 9)], col)
        line(d, (4, 8), (12, 8), col2, 1)
        return outline(img)
    if kind == 'wind':
        for r in range(3):
            a0 = phase * 60 + r * 120
            d.arc([3 + r, 3 + r, 13 - r, 13 - r], a0, a0 + 200, fill=hexc(col if r % 2 == 0 else col2), width=1)
        return img
    # fireball / water orb
    for i in range(3):
        x = 3 - i * 2 + (phase % 2)
        ell(d, x, 6 + (i % 2), x + 3, 9 + (i % 2), col + '80' if False else lerpc(col, '#00000000', 0.3 + i * 0.2))
    ell(d, 5, 4, 13, 12, col)
    ell(d, 7, 5, 12, 10, col2)
    px(img, 10, 6, '#ffffff')
    return img


def boss(pal, kind, phase, size=80):
    S = size
    img = new(S, S); d = ImageDraw.Draw(img)
    k = S / 80.0
    def P(x, y):
        return (x * k, y * k)
    def R(x0, y0, x1, y1, c):
        rect(d, x0 * k, y0 * k, x1 * k, y1 * k, c)
    def PL(pts, c):
        poly(d, [P(*p) for p in pts], c)
    def E(x0, y0, x1, y1, c):
        ell(d, x0 * k, y0 * k, x1 * k, y1 * k, c)
    bob = [0, 1, 2, 1][phase % 4] if phase < 4 else 0
    armup = phase == 4
    slam = phase == 5
    a, al, ac, ac2 = pal['armor'], pal['armor_l'], pal['acc'], pal['acc2']
    # legs
    R(24, 56, 34, 78, shade(a, .8)); R(46, 56, 56, 78, a)
    R(21, 72, 36, 79, shade(a, .6)); R(44, 72, 59, 79, shade(a, .7))
    # torso
    PL([(18, 24 + bob), (62, 24 + bob), (58, 60), (22, 60)], a)
    PL([(40, 26 + bob), (60, 26 + bob), (56, 58), (40, 58)], al)
    # glowing core / cracks
    E(33, 34 + bob, 47, 48 + bob, ac)
    E(36, 37 + bob, 44, 45 + bob, ac2)
    for (x0, y0, x1, y1) in [(24, 30, 30, 44), (30, 44, 26, 56), (52, 30, 56, 40), (56, 40, 50, 54), (40, 50, 42, 58)]:
        line(d, P(x0, y0 + bob), P(x1, y1 + bob), ac, max(1, int(k)))
    # shoulders
    E(10, 18 + bob, 30, 34 + bob, al); E(50, 18 + bob, 70, 34 + bob, al)
    # head
    PL([(30, 8 + bob), (50, 8 + bob), (53, 22 + bob), (27, 22 + bob)], a)
    R(32, 14 + bob, 38, 17 + bob, ac2); R(42, 14 + bob, 48, 17 + bob, ac2)
    R(33, 19 + bob, 47, 20 + bob, OUT)
    # element crest
    if kind == 'ember':
        PL([(30, 10 + bob), (20, 0 + bob), (24, 12 + bob)], '#d8c8b0'); PL([(50, 10 + bob), (60, 0 + bob), (56, 12 + bob)], '#d8c8b0')
        for i in range(5):
            line(d, P(31 + i * 4, 8 + bob), P(32 + i * 4, 3 + bob - (i % 2) * 2), ac, max(1, int(k)))
    elif kind == 'root':
        for sx, dx in [(32, -1), (48, 1)]:
            line(d, P(sx, 9 + bob), P(sx + dx * 10, -0 + bob), '#6a4a2a', max(2, int(2 * k)))
            line(d, P(sx + dx * 5, 4 + bob), P(sx + dx * 12, 6 + bob), '#6a4a2a', max(1, int(k)))
            E(sx + dx * 10 - 3, -1 + bob, sx + dx * 10 + 3, 5 + bob, ac)
    elif kind == 'tide':
        PL([(30, 9 + bob), (40, -1 + bob), (50, 9 + bob)], ac)
        PL([(18, 22 + bob), (8, 12 + bob), (16, 28 + bob)], ac); PL([(62, 22 + bob), (72, 12 + bob), (64, 28 + bob)], ac)
    elif kind == 'stone':
        for i, (x, y) in enumerate([(28, 4), (36, 1), (44, 2), (52, 5)]):
            R(x, y + bob, x + 6, y + 8 + bob, al)
    elif kind == 'gale':
        PL([(14, 22 + bob), (-2, 2 + bob), (4, 16 + bob), (-2, 26 + bob), (14, 30 + bob)], '#e8eeff')
        PL([(66, 22 + bob), (82, 2 + bob), (76, 16 + bob), (82, 26 + bob), (66, 30 + bob)], '#e8eeff')
        PL([(34, 9 + bob), (40, 0 + bob), (46, 9 + bob)], ac)
    elif kind == 'forge':
        for i, c in enumerate(['#ff7a2a', '#a8e050', '#5ae0f0', '#e0c890', '#e8f4ff']):
            PL([(30 + i * 4, 9 + bob), (32 + i * 4, 0 + bob - (i == 2) * 3), (34 + i * 4, 9 + bob)], ac)
            E(31 + i * 4, 2 + bob, 33 + i * 4, 4 + bob, c)
        for i, c in enumerate(['#ff7a2a', '#a8e050', '#5ae0f0', '#e0c890', '#e8f4ff']):
            ang = i / 5 * 2 * math.pi
            E(40 + 6 * math.cos(ang) - 2, 41 + bob + 6 * math.sin(ang) - 2, 40 + 6 * math.cos(ang) + 2, 41 + bob + 6 * math.sin(ang) + 2, c)
    # arms + fists
    if armup:
        R(6, 0, 18, 26, al); E(2, -2, 22, 14, a)
        R(62, 0, 74, 26, al); E(58, -2, 78, 14, a)
        E(5, 1, 19, 11, ac); E(61, 1, 75, 11, ac)
    elif slam:
        R(8, 30, 20, 66, al); E(2, 60, 26, 79, a)
        R(60, 30, 72, 66, al); E(54, 60, 78, 79, a)
        line(d, P(4, 79), P(24, 79), ac, max(1, int(2 * k))); line(d, P(56, 79), P(76, 79), ac, max(1, int(2 * k)))
    else:
        R(8, 30 + bob, 18, 52 + bob, al); E(4, 48 + bob, 22, 64 + bob, a)
        R(62, 30 + bob, 72, 52 + bob, al); E(58, 48 + bob, 76, 64 + bob, a)
        line(d, P(8, 54 + bob), P(18, 58 + bob), ac, max(1, int(k))); line(d, P(62, 54 + bob), P(72, 58 + bob), ac, max(1, int(k)))
    return outline(img)


def build(o):
    kinds = {'ember': ('hound', 'bat'), 'root': ('stag', 'bat'), 'tide': ('hound', 'eel'), 'stone': ('boar', 'bat'),
             'gale': ('stag', 'hawk'), 'forge': ('wolf', 'wisp')}
    projk = {'ember': 'fire', 'root': 'thorn', 'tide': 'fire', 'stone': 'rock', 'gale': 'wind', 'forge': 'fire'}
    for r, pal in REG.items():
        sheet([soldier(pal, i, 0, r == 'stone') for i in range(4)] + [soldier(pal, 0, 1, r == 'stone'), soldier(pal, 0, 2, r == 'stone')]).save(f'{o}/{r}_soldier.png')
        sheet([thrower(pal, i) for i in range(3)]).save(f'{o}/{r}_thrower.png')
        sheet([beast(pal, kinds[r][0], i) for i in range(4)]).save(f'{o}/{r}_beast.png')
        sheet([flyer(pal, kinds[r][1], i) for i in range(3)]).save(f'{o}/{r}_flyer.png')
        sheet([projectile(pal['acc'], pal['acc2'], projk[r], i) for i in range(3)]).save(f'{o}/{r}_proj.png')
        size = 96 if r == 'forge' else 80
        sheet([boss(pal, r, i, size) for i in range(6)]).save(f'{o}/{r}_boss.png')
    sheet([projectile('#ff6a1a', '#ffe070', 'fire', i) for i in range(3)]).save(f'{o}/player_firestrike.png')


if __name__ == '__main__':
    import sys
    o = sys.argv[1]
    build(o)
    # preview
    rows = []
    for r in REG:
        row = new(32 * 17, 96)
        x = 0
        for nm in ['soldier', 'thrower', 'beast', 'flyer', 'proj']:
            im = Image.open(f'{o}/{r}_{nm}.png')
            row.paste(im, (x, 0), im); x += im.size[0] + 4
        bim = Image.open(f'{o}/{r}_boss.png')
        rows.append((row, bim))
    W = 32 * 17
    prev = Image.new('RGBA', (max(W, 6 * 96), len(rows) * (36 + 100)), (70, 60, 80, 255))
    y = 0
    for row, bim in rows:
        prev.alpha_composite(row, (0, y)); prev.alpha_composite(bim, (0, y + 36)); y += 136
    scale(prev, 2).save(f'{o}/_preview_enemies.png')
