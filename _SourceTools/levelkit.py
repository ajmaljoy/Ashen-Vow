"""Level authoring kit: a grid canvas with helpers, a reachability checker,
and an exporter to Godot 3 .tscn level scenes."""
from tscn import *
from collections import deque

SOLID = set('#X')


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.g = [[' '] * w for _ in range(h)]
        self.signs = []
        self.extra = {}   # (x,y) -> dict of instance overrides
        self.wet = set()  # item cells that are inside water

    def put(self, x, y, ch, **kw):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.g[y][x] = ch
            if kw:
                self.extra[(x, y)] = kw

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            if (x, y) in self.wet:
                return 'W'
            return self.g[y][x]
        return '#'

    def fill(self, x0, y0, x1, y1, ch='#'):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, ch)

    def ground(self, x0, x1, top):
        self.fill(x0, top, x1, self.h - 1, '#')

    def plank(self, x0, x1, y):
        for x in range(x0, x1 + 1):
            self.put(x, y, '=')

    def pit(self, x0, x1, kind=' ', depth_from=None):
        # clear ground columns; fill bottom rows with lava/water/spikes
        for x in range(x0, x1 + 1):
            for y in range(self.h):
                if self.g[y][x] == '#':
                    self.g[y][x] = ' '
        if kind == 'L':
            self.fill(x0, self.h - 3, x1, self.h - 1, 'L')
        elif kind == '^':
            for x in range(x0, x1 + 1):
                self.put(x, self.h - 1, '#')
                self.put(x, self.h - 2, '^')

    def sparks(self, x0, x1, y, step=2):
        for x in range(x0, x1 + 1, step):
            if self.g[y][x] == ' ':
                self.put(x, y, 'o')
            elif self.g[y][x] == 'W':
                self.put(x, y, 'o')
                self.wet.add((x, y))

    def arc_sparks(self, x0, x1, ybase, height=3):
        n = x1 - x0
        for i, x in enumerate(range(x0, x1 + 1)):
            t = i / max(1, n)
            y = int(round(ybase - height * 4 * t * (1 - t)))
            if self.g[y][x] == ' ':
                self.put(x, y, 'o')

    def sign(self, x, y, text):
        self.put(x, y, 'i')
        self.extra[(x, y)] = {'message': text}

    def floor_y(self, x):
        for y in range(self.h):
            if self.g[y][x] in SOLID or self.g[y][x] == '=':
                return y
        return self.h

    def on_ground(self, x, ch, **kw):
        y = self.floor_y(x) - 1
        self.put(x, y, ch, **kw)
        return y


# ---------------------------------------------------------------- reachability
def check(cv, abilities):
    """Coarse BFS over standable cells. Returns set of reached cells and whether goal reached."""
    W, H = cv.w, cv.h
    g = cv.g
    def solid(x, y):
        c = cv.get(x, y)
        if c == 'X':
            return 'shieldbreak' not in abilities
        return c == '#'
    def empty(x, y):
        return not solid(x, y) and cv.get(x, y) not in 'L^'
    def stand(x, y):
        if not (0 <= x < W and 0 <= y < H):
            return False
        if not empty(x, y):
            return False
        below = cv.get(x, y + 1)
        return solid(x, y + 1) or below == '=' or below == 'M' or below == 'N'
    def special(x, y):
        return cv.get(x, y) in 'WVU'
    # moving platforms count as standable along their travel range
    plat = set()
    for y in range(H):
        for x in range(W):
            if g[y][x] == 'M':
                tr = cv.extra.get((x, y), {}).get('tiles', 6)
                for k in range(-1, tr + 2):
                    plat.add((x + k, y - 1))
            if g[y][x] == 'N':
                tr = cv.extra.get((x, y), {}).get('tiles', 5)
                for k in range(0, tr + 1):
                    plat.add((x, y - 1 - k)); plat.add((x - 1, y - 1 - k)); plat.add((x + 1, y - 1 - k))
    start = None
    goals = []
    for y in range(H):
        for x in range(W):
            if g[y][x] == 'P':
                start = (x, y)
            if g[y][x] in 'QZ':
                goals.append((x, y))
    rise = 5 if 'double' in abilities else 3
    reach = 6 if 'dash' in abilities else 5
    seen = {start}
    dq = deque([start])
    def ok(n):
        return n not in seen and 0 <= n[0] < W and 0 <= n[1] < H
    while dq:
        x, y = dq.popleft()
        cand = []
        here_special = special(x, y)
        st = stand(x, y) or (x, y) in plat or here_special
        if cv.get(x, y) == 'W' and 'swim' in abilities:
            for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                if empty(x + dx, y + dy):
                    cand.append((x + dx, y + dy))
            # leap out of water
            for dy in range(1, 4):
                for dx in range(-3, 4):
                    cand.append((x + dx, y - dy))
        if cv.get(x, y) == 'V' and 'climb' in abilities:
            for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                cand.append((x + dx, y + dy))
            for dx in range(-4, 5):
                for dy in range(-3, 1):
                    cand.append((x + dx, y + dy))
        if cv.get(x, y) == 'U' and 'windgust' in abilities:
            cand.append((x, y - 1)); cand.append((x, y - 2))
            for dx in range(-6, 7):
                for dy in range(-1, 3):
                    cand.append((x + dx, y + dy))
        if not st:
            # falling: move down, with drift; gliding gives lots of drift
            drift = 8 if 'windgust' in abilities else 3
            for dx in range(-drift, drift + 1):
                for dy in range(1, 4):
                    cand.append((x + dx, y + dy))
        else:
            cand += [(x + 1, y), (x - 1, y)]
            # jumps
            for dy in range(-rise, 1):
                for dx in range(-reach, reach + 1):
                    cand.append((x + dx, y + dy))
            # drop off ledges with drift
            drift = 10 if 'windgust' in abilities else 5
            for dx in range(-drift, drift + 1):
                for dy in range(1, 6):
                    cand.append((x + dx, y + dy))
        for n in cand:
            if not ok(n):
                continue
            nx, ny = n
            if not empty(nx, ny):
                continue
            # crude clearance: straight-line sample must be empty
            steps = max(abs(nx - x), abs(ny - y))
            clear = True
            for s in range(1, steps):
                sx = round(x + (nx - x) * s / steps)
                sy = round(y + (ny - y) * s / steps)
                if not empty(sx, sy):
                    # allow arcs: try going up first then across
                    clear = False
                    break
            if not clear:
                # try an "up then across" path for jumps
                if ny <= y:
                    clear = all(empty(x, yy) for yy in range(ny, y)) and all(empty(xx, ny) for xx in range(min(x, nx), max(x, nx) + 1))
                else:
                    clear = all(empty(xx, y) for xx in range(min(x, nx), max(x, nx) + 1)) and all(empty(nx, yy) for yy in range(y, ny + 1))
            if not clear:
                continue
            seen.add(n)
            dq.append(n)
    return seen, all(gl in seen for gl in goals), goals


# ---------------------------------------------------------------- export
def tile_for(cv, x, y):
    def s(xx, yy):
        return cv.get(xx, yy) == '#'
    up, left, right = s(x, y - 1), s(x - 1, y), s(x + 1, y)
    if y == 0:
        up = True
    if not up:
        if not left and not right:
            return 6
        if not left:
            return 2
        if not right:
            return 3
        return 1
    # depth from surface for darker deep fill
    depth = 0
    yy = y
    while yy > 0 and s(x, yy - 1) and depth < 4:
        depth += 1
        yy -= 1
    if not left and x > 0:
        return 4
    if not right and x < cv.w - 1:
        return 5
    return 11 if depth >= 3 else 0


def encode(cells):
    arr = []
    for (x, y, t) in cells:
        arr += [(y << 16) + (x & 0xFFFF), t, 0]
    return Raw('PoolIntArray( ' + ', '.join(str(a) for a in arr) + ' )')


def runs_rect(cv, ch):
    """Greedy rectangles of a char."""
    used = set()
    rects = []
    for y in range(cv.h):
        for x in range(cv.w):
            if cv.get(x, y) == ch and (x, y) not in used:
                x1 = x
                while x1 + 1 < cv.w and cv.get(x1 + 1, y) == ch and (x1 + 1, y) not in used:
                    x1 += 1
                y1 = y
                while y1 + 1 < cv.h and all(cv.get(k, y1 + 1) == ch and (k, y1 + 1) not in used for k in range(x, x1 + 1)):
                    y1 += 1
                for yy in range(y, y1 + 1):
                    for xx in range(x, x1 + 1):
                        used.add((xx, yy))
                rects.append((x, y, x1, y1))
    return rects


AMBIENT = {
    'ember': dict(color=(1, 0.55, 0.2, 0.8), dir=(0, -1), vel=25, grav=(0, -5)),
    'root': dict(color=(0.55, 0.85, 0.35, 0.8), dir=(0.3, 1), vel=18, grav=(4, 6)),
    'tide': dict(color=(0.7, 0.95, 1.0, 0.6), dir=(0, -1), vel=20, grav=(0, -6)),
    'stone': dict(color=(0.8, 0.78, 0.72, 0.5), dir=(0.2, 1), vel=14, grav=(0, 8)),
    'gale': dict(color=(1, 1, 1, 0.55), dir=(1, 0), vel=150, grav=(0, 0)),
    'forge': dict(color=(1, 0.8, 0.3, 0.8), dir=(0, -1), vel=30, grav=(0, -5)),
}
TYPE = {'S': 'Soldier', 'T': 'Thrower', 'D': 'Beast', 'F': 'Flyer'}


def export(cv, path, name, region, level_index, intro, boss_lines, victory, shrine_lines):
    sc = Scene()
    cap = region.capitalize()
    sc.node(name, 'Node2D', script=sc.ext_res('res://Scripts/Levels/LevelBase.gd', 'Script'), level_index=level_index,
            intro_lines=intro, boss_lines=boss_lines, victory_lines=victory)
    # background
    sc.node('Background', 'ParallaxBackground', '.')
    for i, (ms, mod) in enumerate([(0.05, 1.0), (0.2, 1.0), (0.45, 0.85)]):
        sc.node('L%d' % i, 'ParallaxLayer', 'Background', motion_scale=V2(ms, 0), motion_mirroring=V2(640, 0))
        sc.node('Sprite', 'Sprite', 'Background/L%d' % i, centered=False, modulate=Col(mod, mod, mod, 1),
                texture=sc.ext_res('res://Assets/Backgrounds/bg_%s_%d.png' % (region, i), 'Texture'))
    ts = sc.ext_res('res://Resources/TileSets/tiles_%s.tres' % region, 'TileSet')
    # backwall: empty cells covered by a ceiling
    back = []
    for x in range(cv.w):
        covered = False
        for y in range(cv.h):
            c = cv.g[y][x]
            if c == '#':
                covered = True
            elif covered and c not in 'LW':
                back.append((x, y, 8))
    sc.node('BackWall', 'TileMap', '.', modulate=Col(0.6, 0.55, 0.6, 1), tile_set=ts, cell_size=V2(16, 16),
            collision_layer=0, collision_mask=0, format=1, tile_data=encode(back))
    sc.node('Decor', 'Node2D', '.')
    # world tiles
    cells = []
    for y in range(cv.h):
        for x in range(cv.w):
            c = cv.g[y][x]
            if c == '#':
                cells.append((x, y, tile_for(cv, x, y)))
            elif c == '=':
                cells.append((x, y, 7))
            elif c == '^':
                cells.append((x, y, 10))
    sc.node('World', 'TileMap', '.', tile_set=ts, cell_size=V2(16, 16), collision_layer=1, collision_mask=0, format=1,
            tile_data=encode(cells))
    sc.node('Hazards', 'Node2D', '.')
    sc.node('Zones', 'Node2D', '.')
    sc.node('Objects', 'Node2D', '.')
    sc.node('Enemies', 'Node2D', '.')
    hz = sc.ext_res('res://Scripts/Objects/Hazard.gd', 'Script')
    zn = sc.ext_res('res://Scripts/Objects/Zone.gd', 'Script')
    strip = sc.ext_res('res://Scripts/Objects/TileStrip.gd', 'Script')
    k = 0
    # spikes
    for (x0, y0, x1, y1) in runs_rect(cv, '^'):
        k += 1
        w = (x1 - x0 + 1) * 16
        sc.node('Spikes%d' % k, 'Area2D', 'Hazards', position=V2(x0 * 16 + w / 2, y0 * 16 + 12), script=hz, collision_layer=0, collision_mask=6, monitorable=False)
        sc.node('CollisionShape2D', 'CollisionShape2D', 'Hazards/Spikes%d' % k, shape=sc.sub('RectangleShape2D', extents=V2(w / 2 - 2, 4)))
    # lava
    for (x0, y0, x1, y1) in runs_rect(cv, 'L'):
        k += 1
        w, h = (x1 - x0 + 1) * 16, (y1 - y0 + 1) * 16
        sc.node('Lava%d' % k, 'Area2D', 'Hazards', position=V2(x0 * 16, y0 * 16), script=hz, collision_layer=0, collision_mask=6, monitorable=False)
        sc.node('Strip', 'Node2D', 'Hazards/Lava%d' % k, script=strip, texture=sc.ext_res('res://Assets/Sprites/Props/lava.png', 'Texture'),
                size_tiles=V2(x1 - x0 + 1, y1 - y0 + 1), frames=4, fps=5.0)
        sc.node('Glow', 'CPUParticles2D', 'Hazards/Lava%d' % k, position=V2(w / 2, 4), amount=max(4, w // 16), lifetime=1.6, emission_shape=2,
                emission_rect_extents=V2(w / 2, 2), direction=V2(0, -1), spread=15.0, gravity=V2(0, -10), initial_velocity=18.0,
                scale_amount=2.0, color=Col(1, 0.6, 0.2, 0.9))
        sc.node('CollisionShape2D', 'CollisionShape2D', 'Hazards/Lava%d' % k, position=V2(w / 2, h / 2 + 4),
                shape=sc.sub('RectangleShape2D', extents=V2(w / 2, h / 2 - 2)))
    # vines
    for (x0, y0, x1, y1) in runs_rect(cv, 'V'):
        k += 1
        w, h = (x1 - x0 + 1) * 16, (y1 - y0 + 1) * 16
        sc.node('Vine%d' % k, 'Area2D', 'Zones', position=V2(x0 * 16, y0 * 16), script=zn, kind='vine', collision_layer=0, collision_mask=2, monitorable=False)
        sc.node('Strip', 'Node2D', 'Zones/Vine%d' % k, script=strip, texture=sc.ext_res('res://Assets/Sprites/Props/vine.png', 'Texture'),
                size_tiles=V2(x1 - x0 + 1, y1 - y0 + 1), frames=1, vertical=True)
        sc.node('CollisionShape2D', 'CollisionShape2D', 'Zones/Vine%d' % k, position=V2(w / 2, h / 2),
                shape=sc.sub('RectangleShape2D', extents=V2(max(4, w / 2 - 4), h / 2)))
    # updrafts
    for (x0, y0, x1, y1) in runs_rect(cv, 'U'):
        k += 1
        w, h = (x1 - x0 + 1) * 16, (y1 - y0 + 1) * 16
        sc.node('Updraft%d' % k, 'Area2D', 'Zones', position=V2(x0 * 16, y0 * 16), script=zn, kind='updraft', collision_layer=0, collision_mask=2, monitorable=False)
        sc.node('Wind', 'CPUParticles2D', 'Zones/Updraft%d' % k, position=V2(w / 2, h), amount=max(8, h // 10), lifetime=h / 120.0,
                emission_shape=2, emission_rect_extents=V2(w / 2, 2), direction=V2(0, -1), spread=4.0, gravity=V2(0, 0), initial_velocity=120.0,
                scale_amount=1.5, color=Col(0.9, 0.95, 1, 0.55))
        sc.node('CollisionShape2D', 'CollisionShape2D', 'Zones/Updraft%d' % k, position=V2(w / 2, h / 2),
                shape=sc.sub('RectangleShape2D', extents=V2(w / 2, h / 2)))
    # objects
    def inst(path, nm, parent, **kw):
        return sc.node(nm, parent=parent, instance=sc.ext_res(path, 'PackedScene'), **kw)
    cnt = {}
    def nid(p):
        cnt[p] = cnt.get(p, 0) + 1
        return '%s%d' % (p, cnt[p])
    boss_pos = None
    for y in range(cv.h):
        for x in range(cv.w):
            c = cv.g[y][x]
            ex = cv.extra.get((x, y), {})
            cx, cy = x * 16 + 8, y * 16 + 8
            foot = V2(x * 16 + 8, (y + 1) * 16)
            if c == 'P':
                pass
            elif c == 'o':
                inst('res://Scenes/Objects/Spark.tscn', nid('Spark'), 'Objects', position=V2(cx, cy))
            elif c == 'h':
                inst('res://Scenes/Objects/HeartPickup.tscn', nid('Heart'), 'Objects', position=V2(cx, cy))
            elif c == 'C':
                inst('res://Scenes/Objects/Checkpoint.tscn', nid('Checkpoint'), 'Objects', position=foot)
            elif c == 'i':
                inst('res://Scenes/Objects/SignBoard.tscn', nid('Sign'), 'Objects', position=foot, message=ex.get('message', ''))
            elif c in 'Aa':
                ab = ex.get('ability', 'dash')
                inst('res://Scenes/Objects/AbilityShrine.tscn', nid('Shrine'), 'Objects', position=foot, ability_id=ab,
                     lines=shrine_lines.get(ab, []))
            elif c == 'M':
                tiles = ex.get('tiles', 6)
                inst('res://Scenes/Objects/MovingPlatform_%s.tscn' % region, nid('Platform'), 'Objects', position=V2(x * 16 + 8, y * 16),
                     travel=V2(tiles * 16, 0), period=ex.get('period', 4.0))
            elif c == 'N':
                tiles = ex.get('tiles', 5)
                inst('res://Scenes/Objects/MovingPlatform_%s.tscn' % region, nid('Lift'), 'Objects', position=V2(x * 16 + 8, y * 16),
                     travel=V2(0, -tiles * 16), period=ex.get('period', 4.0))
            elif c == 'X':
                inst('res://Scenes/Objects/Breakable_%s.tscn' % region, nid('Cracked'), 'Objects', position=foot)
            elif c in TYPE:
                pos = V2(cx, cy) if c == 'F' else foot
                inst('res://Scenes/Actors/Enemies/%s%s.tscn' % (cap, TYPE[c]), nid(TYPE[c]), 'Enemies', position=pos)
            elif c == 't':
                inst('res://Scenes/Objects/Torch.tscn', nid('Torch'), 'Decor', position=V2(cx, cy))
            elif c == 'b':
                sc.node(nid('Banner'), 'Sprite', 'Decor', position=V2(cx, cy + 12), modulate=HexCol(ex.get('color', 'a02418')),
                        texture=sc.ext_res('res://Assets/Sprites/Props/banner.png', 'Texture'))
            elif c == 'c':
                sc.node(nid('Chain'), 'Sprite', 'Decor', position=V2(cx, cy), region_enabled=True, region_rect=R2(0, 0, 8, 16),
                        texture=sc.ext_res('res://Assets/Sprites/Props/chain.png', 'Texture'))
    # boss setup
    for y in range(cv.h):
        for x in range(cv.w):
            c = cv.g[y][x]
            foot = V2(x * 16 + 8, (y + 1) * 16)
            if c == 'G':
                inst('res://Scenes/Objects/BossGate.tscn', 'BossGate', '.', position=foot)
            elif c == 'K':
                inst('res://Scenes/Objects/BossTrigger.tscn', 'BossTrigger', '.', position=foot)
            elif c == 'Z':
                inst('res://Scenes/Actors/Bosses/Boss%s.tscn' % cap, 'Boss', '.', position=foot)
            elif c == 'Q':
                inst('res://Scenes/Objects/Portal.tscn', 'Portal', '.', position=foot)
            elif c == '[':
                sc.node('ArenaLeft', 'Position2D', '.', position=V2(x * 16, y * 16))
            elif c == ']':
                sc.node('ArenaRight', 'Position2D', '.', position=V2(x * 16 + 16, y * 16))
    # player
    for y in range(cv.h):
        for x in range(cv.w):
            if cv.g[y][x] == 'P':
                inst('res://Scenes/Actors/Player.tscn', 'Player', '.', position=V2(x * 16 + 8, (y + 1) * 16))
    # water in front of the player
    sc.node('Water', 'Node2D', '.', z_index=3)
    for (x0, y0, x1, y1) in runs_rect(cv, 'W'):
        k += 1
        w, h = (x1 - x0 + 1) * 16, (y1 - y0 + 1) * 16
        top_is_surface = cv.get(x0, y0 - 1) not in 'W#'
        sc.node('Pool%d' % k, 'Area2D', 'Water', position=V2(x0 * 16, y0 * 16), script=zn, kind='water', collision_layer=0, collision_mask=2, monitorable=False)
        sc.node('Strip', 'Node2D', 'Water/Pool%d' % k, script=strip, texture=sc.ext_res('res://Assets/Sprites/Props/water.png', 'Texture'),
                size_tiles=V2(x1 - x0 + 1, y1 - y0 + 1), frames=4, fps=4.0, surface_only_top=top_is_surface)
        sc.node('CollisionShape2D', 'CollisionShape2D', 'Water/Pool%d' % k, position=V2(w / 2, h / 2 + 3),
                shape=sc.sub('RectangleShape2D', extents=V2(w / 2, h / 2 - 3)))
    # camera + ambient particles
    am = AMBIENT[region]
    sc.node('GameCamera', 'Camera2D', '.', script=sc.ext_res('res://Scripts/Levels/GameCamera.gd', 'Script'), current=True)
    sc.node('Ambient', 'CPUParticles2D', 'GameCamera', amount=40, lifetime=6.0, preprocess=6.0, local_coords=False,
            emission_shape=2, emission_rect_extents=V2(360, 210), direction=V2(*am['dir']), spread=25.0, gravity=V2(*am['grav']),
            initial_velocity=am['vel'], initial_velocity_random=0.5, scale_amount=1.5, scale_amount_random=0.5, color=Col(*am['color']))
    inst('res://Scenes/UI/HUD.tscn', 'HUD', '.')
    inst('res://Scenes/UI/PauseMenu.tscn', 'PauseMenu', '.')
    inst('res://Scenes/UI/DialogueBox.tscn', 'DialogueBox', '.')
    inst('res://Scenes/UI/LevelComplete.tscn', 'LevelComplete', '.')
    sc.save(path)
