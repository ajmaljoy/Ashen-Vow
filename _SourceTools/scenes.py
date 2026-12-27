"""Builds all non-level .tscn scenes for Ashen Vow."""
import os, sys
from tscn import *
from build_res_frames import frames_res

P = sys.argv[1]
REGIONS = ['ember', 'root', 'tide', 'stone', 'gale', 'forge']
FONT = {k: 'res://Resources/Fonts/%s.tres' % k for k in ['ui', 'ui_outline', 'title', 'title_outline', 'title_big', 'title_huge']}
os.makedirs(f'{P}/Scenes/Actors/Enemies', exist_ok=True)
os.makedirs(f'{P}/Scenes/Actors/Bosses', exist_ok=True)

# ---------------------------------------------------------------- extra sprite frames
SF = 'res://Resources/SpriteFrames/'
frames_res(f'{P}/Resources/SpriteFrames/slash.tres', [('default', 'res://Assets/Sprites/FX/slash.png', 32, 32, [0, 1, 2], 18, False)])
for r in REGIONS:
    frames_res(f'{P}/Resources/SpriteFrames/shard_{r}.tres', [('default', 'res://Assets/Sprites/Props/shard_%s.png' % r, 16, 16, [0, 1, 2, 3], 6, True)])
frames_res(f'{P}/Resources/SpriteFrames/spark.tres', [('default', 'res://Assets/Sprites/Props/spark.png', 10, 10, [0, 1, 2, 3, 2, 1], 10, True)])
frames_res(f'{P}/Resources/SpriteFrames/torch.tres', [('default', 'res://Assets/Sprites/Props/torch.png', 16, 32, [0, 1, 2], 8, True)])
frames_res(f'{P}/Resources/SpriteFrames/portal.tres', [('default', 'res://Assets/Sprites/Props/portal.png', 48, 64, [0, 1, 2, 3], 8, True)])
frames_res(f'{P}/Resources/SpriteFrames/checkpoint.tres', [('unlit', 'res://Assets/Sprites/Props/checkpoint.png', 16, 24, [0], 1, True),
                                                          ('lit', 'res://Assets/Sprites/Props/checkpoint.png', 16, 24, [1, 2, 3], 8, True)])


def flash_mat(sc):
    return sc.sub('ShaderMaterial', resource_local_to_scene=True,
                  shader=sc.ext_res('res://Resources/Shaders/flash.shader', 'Shader'), shader_param__flash=0.0,
                  shader_param__flash_color=Col(1, 1, 1, 1))


def rshape(sc, ex, ey):
    return sc.sub('RectangleShape2D', extents=V2(ex, ey))


def cshape(sc, r):
    return sc.sub('CircleShape2D', radius=r)


def add_mat(sc):
    return sc.sub('CanvasItemMaterial', blend_mode=1)


# ---------------------------------------------------------------- UI helpers
def ctl(sc, name, typ, parent, x, y, w, h, **kw):
    kw.setdefault('margin_left', x); kw.setdefault('margin_top', y)
    kw.setdefault('margin_right', x + w); kw.setdefault('margin_bottom', y + h)
    return sc.node(name, typ, parent, **kw)


def label(sc, name, parent, x, y, w, h, text, font='ui', color=None, align=0, valign=0, wrap=False, **kw):
    props = dict(text=text, align=align, valign=valign)
    props['custom_fonts/font'] = sc.ext_res(FONT[font], 'DynamicFont')
    if color:
        props['custom_colors/font_color'] = HexCol(color)
    if wrap:
        props['autowrap'] = True
        props['rect_min_size'] = V2(w, 0)
    props['mouse_filter'] = 2
    props.update(kw)
    return ctl(sc, name, 'Label', parent, x, y, w, h, **props)


def tex(sc, path, typ='Texture'):
    return sc.ext_res(path, typ)


def atlas(sc, path, x, y, w, h):
    return sc.sub('AtlasTexture', atlas=tex(sc, path), region=R2(x, y, w, h))


def texrect(sc, name, parent, x, y, w, h, texture, expand=True, stretch=6, **kw):
    kw.update(texture=texture, expand=expand, stretch_mode=stretch, mouse_filter=2)
    return ctl(sc, name, 'TextureRect', parent, x, y, w, h, **kw)


def button(sc, name, parent, x, y, w, h, text, **kw):
    return ctl(sc, name, 'Button', parent, x, y, w, h, text=text, **kw)


def full(sc, name, typ, parent, **kw):
    kw.update(anchor_right=1.0, anchor_bottom=1.0)
    return sc.node(name, typ, parent, **kw)


def stars_box(sc, parent, x, y, size=16, name='Stars'):
    sc.node(name, 'HBoxContainer', parent, margin_left=x, margin_top=y, margin_right=x + size * 3 + 4, margin_bottom=y + size,
            custom_constants__separation=2, mouse_filter=2)
    for i in range(3):
        sc.node('S%d' % i, 'TextureRect', parent + '/' + name, rect_min_size=V2(size, size), expand=True, stretch_mode=6,
                texture=tex(sc, 'res://Assets/Sprites/UI/star_empty.png'), mouse_filter=2)


def bg_layers(sc, parent, region, tint=None):
    for i in range(3):
        kw = {}
        if tint:
            kw['modulate'] = HexCol(tint)
        sc.node('L%d' % i, 'TextureRect', parent, margin_right=640, margin_bottom=360, mouse_filter=2,
                texture=tex(sc, 'res://Assets/Backgrounds/bg_%s_%d.png' % (region, i)), **kw)


def embers(sc, parent, name='Embers', color=(1, 0.6, 0.2, 0.8), x=320, y=380, amount=40, w=340, up=True):
    sc.node(name, 'CPUParticles2D', parent, position=V2(x, y), amount=amount, lifetime=7.0, preprocess=7.0,
            emission_shape=2, emission_rect_extents=V2(w, 4), direction=V2(0, -1 if up else 1), spread=20.0, gravity=V2(0, 0),
            initial_velocity=28.0, initial_velocity_random=0.6, scale_amount=2.0, scale_amount_random=0.5,
            color=Col(*color), angular_velocity=0.0)


# ================================================================= ACTORS
def player():
    sc = Scene()
    sc.node('Player', 'KinematicBody2D', script=tex(sc, 'res://Scripts/Actors/Player.gd', 'Script'), collision_layer=2, collision_mask=1)
    sc.node('Sprite', 'AnimatedSprite', '.', position=V2(0, -14), frames=tex(sc, SF + 'kael.tres', 'SpriteFrames'), animation='idle', playing=True)
    sc.node('CollisionShape2D', 'CollisionShape2D', '.', position=V2(0, -11), shape=rshape(sc, 5, 11))
    sc.node('AttackArea', 'Area2D', '.', collision_layer=8, collision_mask=4, monitorable=False)
    sc.node('CollisionShape2D', 'CollisionShape2D', 'AttackArea', position=V2(15, -12), shape=rshape(sc, 13, 12))
    sc.node('SmashArea', 'Area2D', '.', collision_layer=8, collision_mask=4, monitorable=False)
    sc.node('CollisionShape2D', 'CollisionShape2D', 'SmashArea', position=V2(14, -12), shape=rshape(sc, 24, 15))
    sc.node('Dust', 'CPUParticles2D', '.', emitting=False, amount=10, lifetime=0.45, one_shot=True, explosiveness=1.0,
            direction=V2(0, -1), spread=80.0, gravity=V2(0, 120), initial_velocity=40.0, initial_velocity_random=0.5,
            scale_amount=2.0, color=Col(0.85, 0.75, 0.6, 0.8))
    sc.save(f'{P}/Scenes/Actors/Player.tscn')


def projectile():
    sc = Scene()
    sc.node('Projectile', 'Area2D', script=tex(sc, 'res://Scripts/Actors/Projectile.gd', 'Script'), collision_layer=16, collision_mask=3)
    sc.node('Sprite', 'AnimatedSprite', '.', frames=tex(sc, SF + 'ember_proj.tres', 'SpriteFrames'), playing=True)
    sc.node('CollisionShape2D', 'CollisionShape2D', '.', shape=cshape(sc, 4.0))
    sc.save(f'{P}/Scenes/Actors/Projectile.tscn')
    sc = Scene()
    sc.node('PlayerFire', 'Area2D', script=tex(sc, 'res://Scripts/Actors/PlayerFire.gd', 'Script'), collision_layer=8, collision_mask=21)
    sc.node('Glow', 'Sprite', '.', modulate=Col(1, 0.5, 0.15, 0.6), scale=V2(0.5, 0.5), material=add_mat(sc),
            texture=tex(sc, 'res://Assets/Sprites/FX/glow.png'))
    sc.node('Sprite', 'AnimatedSprite', '.', scale=V2(1.3, 1.3), frames=tex(sc, SF + 'player_firestrike.tres', 'SpriteFrames'), playing=True)
    sc.node('CollisionShape2D', 'CollisionShape2D', '.', shape=cshape(sc, 6.0))
    sc.node('Trail', 'CPUParticles2D', '.', amount=16, lifetime=0.35, local_coords=False, direction=V2(-1, 0), spread=30.0,
            gravity=V2(0, -40), initial_velocity=20.0, scale_amount=2.0, color=Col(1, 0.6, 0.2, 0.8))
    sc.save(f'{P}/Scenes/Actors/PlayerFire.tscn')


ENEMY = {
    'ember': dict(proj_arc=True, push=False, names=('Ash-forged Sentinel', 'Forge-Thrower', 'Cinder Hound', 'Cinder Bat'), color='ff8a3a'),
    'root': dict(proj_arc=False, push=False, names=('Thorn-Warden Pikeman', 'Thorn-Slinger', 'Venom-Stag', 'Thorn Wasp'), color='a8e050'),
    'tide': dict(proj_arc=False, push=False, names=('Drowned Marine', 'Harpoon-Marine', 'Reef Hound', 'Riptide Eel'), color='5ae0f0'),
    'stone': dict(proj_arc=True, push=False, names=('Shield-Bearer', 'Rock-Cannoneer', 'Rock-Boar', 'Crag Bat'), color='e0c890'),
    'gale': dict(proj_arc=False, push=True, names=('Wind-Lancer', 'Gust-Caller', 'Sky-Stag', 'Storm-Hawk'), color='e8f4ff'),
    'forge': dict(proj_arc=True, push=False, names=('Elite Sentinel', 'Elite Thrower', 'Glass-Wolf', 'Ember Wisp'), color='ffd040'),
}


def enemies():
    for r, cfg in ENEMY.items():
        cap = r.capitalize()
        elite = r == 'forge'
        # --- soldier
        sc = Scene()
        sc.node('%sSoldier' % cap, 'KinematicBody2D', script=tex(sc, 'res://Scripts/Actors/Soldier.gd', 'Script'), collision_layer=4,
                collision_mask=1, max_hp=4 if elite else 3, shielded=r in ('stone', 'forge'), death_color=HexCol(cfg['color']),
                editor_description=cfg['names'][0])
        sc.node('Sprite', 'AnimatedSprite', '.', material=flash_mat(sc), position=V2(0, -14),
                frames=tex(sc, SF + '%s_soldier.tres' % r, 'SpriteFrames'), animation='walk', playing=True)
        sc.node('CollisionShape2D', 'CollisionShape2D', '.', position=V2(0, -12), shape=rshape(sc, 6, 12))
        sc.node('Hitbox', 'Area2D', '.', collision_layer=16, collision_mask=2, monitorable=False)
        sc.node('CollisionShape2D', 'CollisionShape2D', 'Hitbox', position=V2(0, -12), shape=rshape(sc, 6, 11))
        sc.node('StrikeArea', 'Area2D', '.', collision_layer=16, collision_mask=2, monitorable=False)
        sc.node('CollisionShape2D', 'CollisionShape2D', 'StrikeArea', position=V2(16, -12), shape=rshape(sc, 14, 11))
        sc.save(f'{P}/Scenes/Actors/Enemies/{cap}Soldier.tscn')
        # --- thrower
        sc = Scene()
        sc.node('%sThrower' % cap, 'KinematicBody2D', script=tex(sc, 'res://Scripts/Actors/Thrower.gd', 'Script'), collision_layer=4,
                collision_mask=1, max_hp=3 if elite else 2, arc=cfg['proj_arc'], push=cfg['push'], death_color=HexCol(cfg['color']),
                projectile_frames=tex(sc, SF + '%s_proj.tres' % r, 'SpriteFrames'), cooldown=1.8 if elite else 2.3,
                editor_description=cfg['names'][1])
        sc.node('Sprite', 'AnimatedSprite', '.', material=flash_mat(sc), position=V2(0, -14),
                frames=tex(sc, SF + '%s_thrower.tres' % r, 'SpriteFrames'), animation='idle', playing=True)
        sc.node('CollisionShape2D', 'CollisionShape2D', '.', position=V2(0, -11), shape=rshape(sc, 6, 11))
        sc.node('Hitbox', 'Area2D', '.', collision_layer=16, collision_mask=2, monitorable=False)
        sc.node('CollisionShape2D', 'CollisionShape2D', 'Hitbox', position=V2(0, -11), shape=rshape(sc, 6, 10))
        sc.save(f'{P}/Scenes/Actors/Enemies/{cap}Thrower.tscn')
        # --- beast
        sc = Scene()
        sc.node('%sBeast' % cap, 'KinematicBody2D', script=tex(sc, 'res://Scripts/Actors/Beast.gd', 'Script'), collision_layer=4,
                collision_mask=1, max_hp=4 if elite else 3, death_color=HexCol(cfg['color']), charge_speed=240.0 if elite else 210.0,
                editor_description=cfg['names'][2])
        sc.node('Sprite', 'AnimatedSprite', '.', material=flash_mat(sc), position=V2(0, -14),
                frames=tex(sc, SF + '%s_beast.tres' % r, 'SpriteFrames'), animation='run', playing=True)
        sc.node('CollisionShape2D', 'CollisionShape2D', '.', position=V2(0, -8), shape=rshape(sc, 11, 8))
        sc.node('Hitbox', 'Area2D', '.', collision_layer=16, collision_mask=2, monitorable=False)
        sc.node('CollisionShape2D', 'CollisionShape2D', 'Hitbox', position=V2(1, -9), shape=rshape(sc, 11, 7))
        sc.save(f'{P}/Scenes/Actors/Enemies/{cap}Beast.tscn')
        # --- flyer
        sc = Scene()
        sc.node('%sFlyer' % cap, 'KinematicBody2D', script=tex(sc, 'res://Scripts/Actors/Flyer.gd', 'Script'), collision_layer=4,
                collision_mask=0, max_hp=2 if elite else 1, death_color=HexCol(cfg['color']), editor_description=cfg['names'][3])
        sc.node('Sprite', 'AnimatedSprite', '.', material=flash_mat(sc), frames=tex(sc, SF + '%s_flyer.tres' % r, 'SpriteFrames'),
                animation='fly', playing=True)
        sc.node('CollisionShape2D', 'CollisionShape2D', '.', shape=rshape(sc, 8, 6))
        sc.node('Hitbox', 'Area2D', '.', collision_layer=16, collision_mask=2, monitorable=False)
        sc.node('CollisionShape2D', 'CollisionShape2D', 'Hitbox', shape=rshape(sc, 7, 5))
        sc.save(f'{P}/Scenes/Actors/Enemies/{cap}Flyer.tscn')


BOSSES = {
    'ember': ('Warden of Ember', 14, ['slam', 'volley', 'charge']),
    'root': ('Warden of Root', 16, ['volley', 'summon', 'slam']),
    'tide': ('Warden of Tide', 18, ['rain', 'volley', 'charge']),
    'stone': ('Warden of Stone', 20, ['slam', 'rain', 'charge']),
    'gale': ('Warden of Gale', 22, ['volley', 'rain', 'summon', 'charge']),
    'forge': ('Warden of the Forge-Heart', 40, ['slam', 'volley', 'rain', 'charge', 'summon']),
}


def bosses():
    for r, (name, hp, pats) in BOSSES.items():
        sc = Scene()
        big = r == 'forge'
        sz = 96 if big else 80
        props = dict(script=tex(sc, 'res://Scripts/Actors/Boss.gd', 'Script'), collision_layer=4, collision_mask=1,
                     boss_name=name, max_hp=hp, patterns=pats, projectile_frames=tex(sc, SF + '%s_proj.tres' % r, 'SpriteFrames'),
                     minion_scene=tex(sc, 'res://Scenes/Actors/Enemies/%sFlyer.tscn' % r.capitalize(), 'PackedScene'),
                     final_boss=big, walk_speed=55.0 if big else 45.0)
        if big:
            props['extra_frames'] = [tex(sc, SF + '%s_proj.tres' % k, 'SpriteFrames') for k in ['ember', 'root', 'tide', 'stone', 'gale']]
        sc.node('Boss', 'KinematicBody2D', **props)
        sc.node('Shadow', 'Sprite', '.', modulate=Col(0, 0, 0, 0.35), scale=V2(1.2 if big else 1.0, 0.18),
                texture=tex(sc, 'res://Assets/Sprites/FX/glow.png'))
        sc.node('Sprite', 'AnimatedSprite', '.', material=flash_mat(sc), position=V2(0, -(sz // 2) + 1),
                frames=tex(sc, SF + '%s_boss.tres' % r, 'SpriteFrames'), animation='idle', playing=True)
        hh = 36 if big else 30
        sc.node('CollisionShape2D', 'CollisionShape2D', '.', position=V2(0, -hh), shape=rshape(sc, 24 if big else 22, hh))
        sc.node('Hitbox', 'Area2D', '.', collision_layer=16, collision_mask=2, monitorable=False)
        sc.node('CollisionShape2D', 'CollisionShape2D', 'Hitbox', position=V2(0, -hh), shape=rshape(sc, 24 if big else 22, hh - 2))
        sc.node('CoreGlow', 'Sprite', '.', position=V2(0, -(sz // 2) + 2), material=add_mat(sc), modulate=Col(1, 0.6, 0.2, 0.35),
                scale=V2(1.0, 1.0), texture=tex(sc, 'res://Assets/Sprites/FX/glow.png'))
        sc.save(f'{P}/Scenes/Actors/Bosses/Boss{r.capitalize()}.tscn')


# ================================================================= OBJECTS
def objects():
    O = 'res://Scripts/Objects/'
    # Spark
    sc = Scene()
    sc.node('Spark', 'Area2D', groups=['spark_total'], script=tex(sc, O + 'Spark.gd', 'Script'), collision_layer=32, collision_mask=2, monitorable=False)
    sc.node('Glow', 'Sprite', '.', modulate=Col(1, 0.7, 0.2, 0.35), scale=V2(0.35, 0.35), material=add_mat(sc), texture=tex(sc, 'res://Assets/Sprites/FX/glow.png'))
    sc.node('Sprite', 'AnimatedSprite', '.', frames=tex(sc, SF + 'spark.tres', 'SpriteFrames'), playing=True)
    sc.node('CollisionShape2D', 'CollisionShape2D', '.', shape=cshape(sc, 7.0))
    sc.save(f'{P}/Scenes/Objects/Spark.tscn')
    # Heart
    sc = Scene()
    sc.node('HeartPickup', 'Area2D', script=tex(sc, O + 'HeartPickup.gd', 'Script'), collision_layer=32, collision_mask=2, monitorable=False)
    sc.node('Sprite', 'Sprite', '.', texture=tex(sc, 'res://Assets/Sprites/Props/heart_pickup.png'))
    sc.node('CollisionShape2D', 'CollisionShape2D', '.', shape=cshape(sc, 7.0))
    sc.save(f'{P}/Scenes/Objects/HeartPickup.tscn')
    # Shard
    sc = Scene()
    sc.node('Shard', 'Area2D', script=tex(sc, O + 'Shard.gd', 'Script'), collision_layer=32, collision_mask=2, monitorable=False)
    sc.node('Glow', 'CPUParticles2D', '.', amount=24, lifetime=1.2, emission_shape=1, emission_sphere_radius=8.0, direction=V2(0, -1),
            spread=180.0, gravity=V2(0, -30), initial_velocity=12.0, scale_amount=2.0, color=Col(1, 0.6, 0.3, 0.9))
    sc.node('Light', 'Sprite', '.', material=add_mat(sc), modulate=Col(1, 0.8, 0.5, 0.5), scale=V2(0.8, 0.8), texture=tex(sc, 'res://Assets/Sprites/FX/glow.png'))
    sc.node('Sprite', 'AnimatedSprite', '.', scale=V2(2, 2), frames=tex(sc, SF + 'shard_ember.tres', 'SpriteFrames'), playing=True)
    sc.node('CollisionShape2D', 'CollisionShape2D', '.', shape=cshape(sc, 12.0))
    sc.save(f'{P}/Scenes/Objects/Shard.tscn')
    # Checkpoint
    sc = Scene()
    sc.node('Checkpoint', 'Area2D', script=tex(sc, O + 'Checkpoint.gd', 'Script'), collision_layer=32, collision_mask=2, monitorable=False)
    sc.node('Light', 'Sprite', '.', position=V2(0, -16), material=add_mat(sc), modulate=Col(1, 0.55, 0.2, 0.45), texture=tex(sc, 'res://Assets/Sprites/FX/glow.png'))
    sc.node('Sprite', 'AnimatedSprite', '.', position=V2(0, -12), frames=tex(sc, SF + 'checkpoint.tres', 'SpriteFrames'), animation='unlit', playing=True)
    sc.node('CollisionShape2D', 'CollisionShape2D', '.', position=V2(0, -16), shape=rshape(sc, 10, 16))
    sc.save(f'{P}/Scenes/Objects/Checkpoint.tscn')
    # Portal
    sc = Scene()
    sc.node('Portal', 'Area2D', script=tex(sc, O + 'Portal.gd', 'Script'), collision_layer=32, collision_mask=2, monitorable=False)
    sc.node('Light', 'Sprite', '.', position=V2(0, -32), material=add_mat(sc), modulate=Col(1, 0.6, 0.3, 0.5), scale=V2(1.6, 1.6), texture=tex(sc, 'res://Assets/Sprites/FX/glow.png'))
    sc.node('Sprite', 'AnimatedSprite', '.', position=V2(0, -32), frames=tex(sc, SF + 'portal.tres', 'SpriteFrames'), playing=True)
    sc.node('Swirl', 'CPUParticles2D', '.', position=V2(0, -32), amount=30, lifetime=1.0, emission_shape=1, emission_sphere_radius=20.0,
            gravity=V2(0, -20), initial_velocity=5.0, orbit_velocity=0.8, scale_amount=2.0, color=Col(1, 0.85, 0.5, 0.9))
    sc.node('CollisionShape2D', 'CollisionShape2D', '.', position=V2(0, -24), shape=rshape(sc, 12, 24))
    sc.save(f'{P}/Scenes/Objects/Portal.tscn')
    # Moving platform (texture chosen by the level via region export -> separate scenes per region)
    for r in REGIONS:
        sc = Scene()
        sc.node('MovingPlatform', 'KinematicBody2D', script=tex(sc, O + 'MovingPlatform.gd', 'Script'), collision_layer=1, collision_mask=0,
                motion__sync_to_physics=True)
        sc.node('Sprite', 'Sprite', '.', position=V2(0, 3), texture=tex(sc, 'res://Assets/Sprites/Props/mplat_%s.png' % r))
        sc.node('CollisionShape2D', 'CollisionShape2D', '.', position=V2(0, 3), shape=rshape(sc, 24, 4), one_way_collision=True)
        sc.save(f'{P}/Scenes/Objects/MovingPlatform_{r}.tscn')
    # Breakable cracked wall (3 tiles tall), per region texture
    for r in REGIONS:
        sc = Scene()
        sc.node('Breakable', 'KinematicBody2D', script=tex(sc, O + 'Breakable.gd', 'Script'), collision_layer=5, collision_mask=0)
        for k in range(3):
            sc.node('Sprite' if k == 0 else 'Sprite%d' % (k + 1), 'Sprite', '.', position=V2(0, -8 - 16 * k),
                    texture=atlas(sc, 'res://Assets/Tiles/tiles_%s.png' % r, 16, 16, 16, 16))
        sc.node('CollisionShape2D', 'CollisionShape2D', '.', position=V2(0, -24), shape=rshape(sc, 8, 24))
        sc.node('Particles', 'CPUParticles2D', '.', position=V2(0, -24), emitting=False, amount=24, lifetime=0.8, one_shot=True,
                explosiveness=1.0, emission_shape=2, emission_rect_extents=V2(8, 22), spread=180.0, gravity=V2(0, 500),
                initial_velocity=120.0, initial_velocity_random=0.5, scale_amount=3.0, color=Col(0.55, 0.5, 0.5, 1))
        sc.save(f'{P}/Scenes/Objects/Breakable_{r}.tscn')
    # Signboard
    sc = Scene()
    sc.node('SignBoard', 'Area2D', script=tex(sc, O + 'SignBoard.gd', 'Script'), collision_layer=32, collision_mask=2, monitorable=False)
    sc.node('Sprite', 'Sprite', '.', position=V2(0, -12), texture=tex(sc, 'res://Assets/Sprites/Props/signboard.png'))
    sc.node('CollisionShape2D', 'CollisionShape2D', '.', position=V2(0, -16), shape=rshape(sc, 28, 20))
    sc.node('Hint', 'PanelContainer', '.', margin_left=-80, margin_top=-74, margin_right=80, margin_bottom=-30, mouse_filter=2)
    label(sc, 'Label', 'Hint', 0, 0, 152, 30, 'Sign', 'ui', None, 1, 1, True, rect_min_size=V2(152, 0))
    sc.save(f'{P}/Scenes/Objects/SignBoard.tscn')
    # Ability shrine
    sc = Scene()
    sc.node('AbilityShrine', 'Area2D', script=tex(sc, O + 'AbilityShrine.gd', 'Script'), collision_layer=32, collision_mask=2, monitorable=False)
    sc.node('Light', 'Sprite', '.', position=V2(0, -26), material=add_mat(sc), modulate=Col(1, 0.75, 0.4, 0.28), scale=V2(0.6, 0.6), texture=tex(sc, 'res://Assets/Sprites/FX/glow.png'))
    sc.node('Pedestal', 'Sprite', '.', position=V2(0, -8), texture=tex(sc, 'res://Assets/Sprites/Props/pedestal.png'))
    sc.node('Sprite', 'AnimatedSprite', '.', position=V2(0, -26), frames=tex(sc, SF + 'shard_forge.tres', 'SpriteFrames'), playing=True)
    sc.node('Motes', 'CPUParticles2D', '.', position=V2(0, -26), amount=12, lifetime=1.5, emission_shape=1, emission_sphere_radius=10.0,
            gravity=V2(0, -15), initial_velocity=4.0, scale_amount=1.5, color=Col(1, 0.85, 0.4, 0.9))
    sc.node('CollisionShape2D', 'CollisionShape2D', '.', position=V2(0, -16), shape=rshape(sc, 12, 16))
    sc.save(f'{P}/Scenes/Objects/AbilityShrine.tscn')
    # Boss trigger
    sc = Scene()
    sc.node('BossTrigger', 'Area2D', script=tex(sc, O + 'BossTrigger.gd', 'Script'), collision_layer=0, collision_mask=2, monitorable=False)
    sc.node('CollisionShape2D', 'CollisionShape2D', '.', position=V2(0, -80), shape=rshape(sc, 8, 80))
    sc.save(f'{P}/Scenes/Objects/BossTrigger.tscn')
    # Boss gate
    sc = Scene()
    sc.node('BossGate', 'StaticBody2D', script=tex(sc, O + 'BossGate.gd', 'Script'), collision_layer=1, collision_mask=0)
    sc.node('Sprite', 'Sprite', '.', position=V2(0, -32), texture=tex(sc, 'res://Assets/Sprites/Props/gate.png'))
    sc.node('CollisionShape2D', 'CollisionShape2D', '.', position=V2(0, -32), shape=rshape(sc, 8, 32), disabled=True)
    sc.save(f'{P}/Scenes/Objects/BossGate.tscn')
    # Torch
    sc = Scene()
    sc.node('Torch', 'Node2D', script=tex(sc, O + 'Torch.gd', 'Script'))
    sc.node('Glow', 'Sprite', '.', position=V2(0, -8), material=add_mat(sc), modulate=Col(1, 0.55, 0.2, 0.35), scale=V2(1.3, 1.3), texture=tex(sc, 'res://Assets/Sprites/FX/glow.png'))
    sc.node('Sprite', 'AnimatedSprite', '.', frames=tex(sc, SF + 'torch.tres', 'SpriteFrames'), playing=True)
    sc.save(f'{P}/Scenes/Objects/Torch.tscn')


# ================================================================= HUD / overlays
def hud():
    sc = Scene()
    sc.node('HUD', 'CanvasLayer', layer=10, script=tex(sc, 'res://Scripts/UI/HUD.gd', 'Script'))
    full(sc, 'Root', 'Control', '.', mouse_filter=2)
    texrect(sc, 'Vignette', 'Root', 0, 0, 640, 360, tex(sc, 'res://Assets/Sprites/FX/vignette.png'), expand=False, stretch=0, modulate=Col(1, 1, 1, 0.6))
    ctl(sc, 'TopLeft', 'Control', 'Root', 6, 6, 300, 50, mouse_filter=2)
    texrect(sc, 'Frame', 'Root/TopLeft', 0, 0, 26, 26, tex(sc, 'res://Assets/Sprites/UI/frame.png'), expand=False, stretch=0)
    texrect(sc, 'Avatar', 'Root/TopLeft', 2, 2, 22, 22, atlas(sc, 'res://Assets/Sprites/Player/kael_portrait.png', 10, 0, 46, 46))
    sc.node('Hearts', 'HBoxContainer', 'Root/TopLeft', margin_left=30, margin_top=2, margin_right=90, margin_bottom=17,
            custom_constants__separation=2, mouse_filter=2)
    for i in range(3):
        sc.node('H%d' % i, 'TextureRect', 'Root/TopLeft/Hearts', rect_min_size=V2(16, 15), expand=True, stretch_mode=6,
                texture=tex(sc, 'res://Assets/Sprites/UI/heart_full.png'), mouse_filter=2)
    texrect(sc, 'SparkIcon', 'Root/TopLeft', 31, 18, 10, 10, atlas(sc, 'res://Assets/Sprites/Props/spark.png', 0, 0, 10, 10))
    label(sc, 'SparkLabel', 'Root/TopLeft', 44, 14, 80, 16, '0 / 0', 'ui_outline', 'ffd28a')
    label(sc, 'Objective', 'Root/TopLeft', 0, 30, 380, 16, '', 'ui_outline', 'e8dcd0')
    ctl(sc, 'TopRight', 'Control', 'Root', 560, 6, 74, 24, mouse_filter=2)
    sc.node('Back', 'Panel', 'Root/TopRight', margin_right=74, margin_bottom=24, mouse_filter=2)
    texrect(sc, 'ShardIcon', 'Root/TopRight', 6, 2, 20, 20, atlas(sc, 'res://Assets/Sprites/Props/shard_ember.png', 0, 0, 16, 16))
    label(sc, 'ShardLabel', 'Root/TopRight', 30, 4, 40, 16, '0/6', 'title_outline', 'ffffff')
    ctl(sc, 'BossBar', 'Control', 'Root', 170, 6, 300, 32, mouse_filter=2)
    label(sc, 'Name', 'Root/BossBar', 0, 0, 300, 16, 'WARDEN', 'title_outline', 'ffd0b0', 1)
    lag_fg = sc.sub('StyleBoxFlat', bg_color=HexCol('ffe0b0'))
    empty = sc.sub('StyleBoxEmpty')
    ctl(sc, 'Lag', 'ProgressBar', 'Root/BossBar', 20, 19, 260, 9, value=100.0, percent_visible=False, mouse_filter=2,
        custom_styles__fg=lag_fg)
    ctl(sc, 'Bar', 'ProgressBar', 'Root/BossBar', 20, 19, 260, 9, value=100.0, percent_visible=False, mouse_filter=2,
        custom_styles__bg=empty)
    ctl(sc, 'AbilityBox', 'Control', 'Root', 6, 324, 200, 30, mouse_filter=2)
    sc.node('Frame', 'Panel', 'Root/AbilityBox', margin_right=30, margin_bottom=30, mouse_filter=2)
    texrect(sc, 'Icon', 'Root/AbilityBox', 5, 5, 20, 20, tex(sc, 'res://Assets/Sprites/UI/icon_dash.png'))
    label(sc, 'Label', 'Root/AbilityBox', 36, 7, 160, 16, 'Dash', 'ui_outline', 'ffffff')
    label(sc, 'Message', 'Root', 0, 244, 640, 18, '', 'ui_outline', 'ffe0a0', 1)
    full(sc, 'TitleCard', 'Control', 'Root', mouse_filter=2)
    label(sc, 'Small', 'Root/TitleCard', 0, 116, 640, 16, 'LEVEL 1', 'title_outline', 'ff9a4a', 1)
    label(sc, 'Big', 'Root/TitleCard', 0, 134, 640, 40, 'WARDEN', 'title_big', 'f4ece0', 1)
    label(sc, 'Sub', 'Root/TitleCard', 0, 178, 640, 16, 'area', 'ui_outline', 'c8b8b0', 1)
    full(sc, 'BossTitle', 'Control', 'Root', mouse_filter=2, rect_pivot_offset=V2(320, 160))
    label(sc, 'Big', 'Root/BossTitle', 0, 136, 640, 40, 'WARDEN', 'title_big', 'ff5a3a', 1)
    label(sc, 'Sub', 'Root/BossTitle', 0, 178, 640, 16, '', 'ui_outline', 'e8dcd0', 1)
    ctl(sc, 'LetterTop', 'ColorRect', 'Root', 0, 0, 640, 0, color=Col(0, 0, 0, 1), mouse_filter=2)
    ctl(sc, 'LetterBottom', 'ColorRect', 'Root', 0, 360, 640, 40, color=Col(0, 0, 0, 1), mouse_filter=2)
    ctl(sc, 'FragmentBanner', 'Panel', 'Root', 200, 272, 240, 46, mouse_filter=2)
    texrect(sc, 'Icon', 'Root/FragmentBanner', 8, 7, 32, 32, atlas(sc, 'res://Assets/Sprites/Props/shard_ember.png', 0, 0, 16, 16))
    label(sc, 'Head', 'Root/FragmentBanner', 48, 6, 190, 16, 'Fragment Reclaimed', 'title_outline', 'ffb070')
    label(sc, 'Name', 'Root/FragmentBanner', 48, 24, 190, 16, 'The Ember Shard', 'ui', 'e8dcd0')
    sc.save(f'{P}/Scenes/UI/HUD.tscn')


def dialogue():
    sc = Scene()
    sc.node('DialogueBox', 'CanvasLayer', layer=20, script=tex(sc, 'res://Scripts/UI/DialogueBox.gd', 'Script'))
    full(sc, 'Root', 'Control', '.', mouse_filter=2)
    ctl(sc, 'Panel', 'Panel', 'Root', 8, 262, 624, 92)
    sc.node('PortraitBack', 'ColorRect', 'Root/Panel', margin_left=6, margin_top=6, margin_right=86, margin_bottom=86, color=HexCol('2a1418'), mouse_filter=2)
    texrect(sc, 'Portrait', 'Root/Panel', 8, 8, 76, 76, tex(sc, 'res://Assets/Sprites/Player/kael_portrait.png'))
    label(sc, 'Name', 'Root/Panel', 96, 8, 300, 16, 'Kael', 'title_outline', 'ff9a4a')
    label(sc, 'Text', 'Root/Panel', 96, 28, 516, 56, '...', 'ui', 'f0e8e0', wrap=True)
    texrect(sc, 'Arrow', 'Root/Panel', 604, 70, 8, 6, tex(sc, 'res://Assets/Sprites/UI/arrow.png'), expand=False, stretch=0)
    sc.save(f'{P}/Scenes/UI/DialogueBox.tscn')


def pause_menu():
    sc = Scene()
    sc.node('PauseMenu', 'CanvasLayer', layer=30, script=tex(sc, 'res://Scripts/UI/PauseMenu.gd', 'Script'))
    full(sc, 'Root', 'Control', '.')
    full(sc, 'Dim', 'ColorRect', 'Root', color=Col(0.03, 0.01, 0.03, 0.7))
    ctl(sc, 'PausePanel', 'Panel', 'Root', 220, 70, 200, 210)
    label(sc, 'Title', 'Root/PausePanel', 0, 10, 200, 20, 'PAUSED', 'title_outline', 'ffb070', 1)
    sc.node('VBox', 'VBoxContainer', 'Root/PausePanel', margin_left=20, margin_top=40, margin_right=180, margin_bottom=200, custom_constants__separation=6)
    for n, t in [('Resume', 'RESUME'), ('Inventory', 'INVENTORY'), ('Restart', 'RETRY CHECKPOINT'), ('Help', 'CONTROLS'), ('Menu', 'MAIN MENU')]:
        sc.node(n, 'Button', 'Root/PausePanel/VBox', text=t, rect_min_size=V2(0, 24), align=0)
    # Inventory
    ctl(sc, 'Inventory', 'Panel', 'Root', 30, 34, 580, 292)
    label(sc, 'Header', 'Root/Inventory', 12, 4, 160, 34, 'INVENTORY', 'title_big', 'f4ece0')
    sc.node('Tabs', 'HBoxContainer', 'Root/Inventory', margin_left=186, margin_top=10, margin_right=500, margin_bottom=32, custom_constants__separation=4)
    for t in ['Map', 'Fragments', 'Abilities', 'Settings']:
        sc.node(t, 'Button', 'Root/Inventory/Tabs', text=t, toggle_mode=True, rect_min_size=V2(72, 22))
    label(sc, 'Close', 'Root/Inventory', 500, 14, 74, 16, '[TAB] CLOSE', 'ui', '8a7a80', 2)
    ctl(sc, 'Line', 'ColorRect', 'Root/Inventory', 8, 40, 564, 1, color=HexCol('6a4a3a'))
    ctl(sc, 'Pages', 'Control', 'Root/Inventory', 10, 48, 560, 236)
    # Map page
    ctl(sc, 'Map', 'Control', 'Root/Inventory/Pages', 0, 0, 560, 236)
    sc.node('List', 'VBoxContainer', 'Root/Inventory/Pages/Map', margin_right=560, margin_bottom=190, custom_constants__separation=6)
    for i in range(6):
        p = 'Root/Inventory/Pages/Map/List'
        sc.node('Row%d' % i, 'HBoxContainer', p, rect_min_size=V2(0, 22))
        sc.node('Name', 'Label', p + '/Row%d' % i, text='level', size_flags_horizontal=3, custom_fonts__font=tex(sc, FONT['ui'], 'DynamicFont'))
        sc.node('Stars', 'HBoxContainer', p + '/Row%d' % i, custom_constants__separation=2)
        for s in range(3):
            sc.node('S%d' % s, 'TextureRect', p + '/Row%d/Stars' % i, rect_min_size=V2(16, 16), expand=True, stretch_mode=6,
                    texture=tex(sc, 'res://Assets/Sprites/UI/star_empty.png'))
    label(sc, 'Stats', 'Root/Inventory/Pages/Map', 0, 206, 560, 20, '', 'ui', 'ffd28a', 1)
    # Fragments page
    ctl(sc, 'Fragments', 'Control', 'Root/Inventory/Pages', 0, 0, 560, 236)
    ctl(sc, 'Left', 'Panel', 'Root/Inventory/Pages/Fragments', 0, 0, 300, 236)
    label(sc, 'Title', 'Root/Inventory/Pages/Fragments/Left', 12, 10, 270, 16, 'Fragments (0/6)', 'title', 'f4ece0')
    sc.node('Slots', 'HBoxContainer', 'Root/Inventory/Pages/Fragments/Left', margin_left=12, margin_top=40, margin_right=290, margin_bottom=80, custom_constants__separation=8)
    for i in range(6):
        pp = 'Root/Inventory/Pages/Fragments/Left/Slots'
        sc.node('Slot%d' % i, 'Panel', pp, rect_min_size=V2(38, 38))
        texrect(sc, 'Icon', pp + '/Slot%d' % i, 3, 3, 32, 32, atlas(sc, 'res://Assets/Sprites/Props/shard_ember.png', 0, 0, 16, 16))
    label(sc, 'Hint', 'Root/Inventory/Pages/Fragments/Left', 12, 96, 276, 60, '', 'ui', 'c8b8b0', wrap=True)
    label(sc, 'Lore', 'Root/Inventory/Pages/Fragments/Left', 12, 160, 276, 70, 'Six shards, six Wardens. Reclaim them all to reforge the heart of Emberhold.', 'ui', '8a7a80', wrap=True)
    ctl(sc, 'Right', 'Panel', 'Root/Inventory/Pages/Fragments', 310, 0, 250, 236)
    label(sc, 'Head', 'Root/Inventory/Pages/Fragments/Right', 12, 10, 226, 16, 'Current Ability', 'title', 'f4ece0')
    texrect(sc, 'Icon', 'Root/Inventory/Pages/Fragments/Right', 12, 36, 40, 40, tex(sc, 'res://Assets/Sprites/UI/icon_firestrike.png'))
    label(sc, 'Name', 'Root/Inventory/Pages/Fragments/Right', 62, 48, 180, 16, 'Fire Strike', 'title_outline', 'ffb070')
    label(sc, 'Desc', 'Root/Inventory/Pages/Fragments/Right', 12, 88, 226, 100, '', 'ui', 'e8dcd0', wrap=True)
    # Abilities page
    ctl(sc, 'Abilities', 'Control', 'Root/Inventory/Pages', 0, 0, 560, 236)
    sc.node('List', 'VBoxContainer', 'Root/Inventory/Pages/Abilities', margin_right=560, margin_bottom=236, custom_constants__separation=4)
    for i in range(7):
        p = 'Root/Inventory/Pages/Abilities/List'
        sc.node('Row%d' % i, 'HBoxContainer', p, rect_min_size=V2(0, 28), custom_constants__separation=8)
        sc.node('Icon', 'TextureRect', p + '/Row%d' % i, rect_min_size=V2(24, 24), expand=True, stretch_mode=6, size_flags_vertical=4)
        sc.node('Name', 'Label', p + '/Row%d' % i, rect_min_size=V2(100, 0), size_flags_vertical=4, custom_fonts__font=tex(sc, FONT['title'], 'DynamicFont'))
        sc.node('Key', 'Label', p + '/Row%d' % i, rect_min_size=V2(130, 0), size_flags_vertical=4, custom_colors__font_color=HexCol('ffb070'))
        sc.node('Desc', 'Label', p + '/Row%d' % i, size_flags_horizontal=3, size_flags_vertical=4, autowrap=True, custom_colors__font_color=HexCol('c8b8b0'))
    # Settings page
    ctl(sc, 'Settings', 'Control', 'Root/Inventory/Pages', 0, 0, 560, 236)
    S = 'Root/Inventory/Pages/Settings'
    label(sc, 'MusicL', S, 40, 30, 120, 16, 'Music volume', 'ui')
    ctl(sc, 'Music', 'HSlider', S, 180, 30, 240, 16, value=80.0)
    label(sc, 'SFXL', S, 40, 64, 120, 16, 'Sound effects', 'ui')
    ctl(sc, 'SFX', 'HSlider', S, 180, 64, 240, 16, value=90.0)
    label(sc, 'FullL', S, 40, 98, 120, 16, 'Fullscreen', 'ui')
    ctl(sc, 'Fullscreen', 'CheckBox', S, 176, 94, 100, 24, text='')
    label(sc, 'Note', S, 40, 150, 480, 60, 'Settings are saved automatically. Gamepads are supported: A jump, X attack, Y fire strike, RB dash, LB shield break, Start pause.', 'ui', '8a7a80', wrap=True)
    # Help panel
    ctl(sc, 'HelpPanel', 'Panel', 'Root', 110, 40, 420, 280)
    label(sc, 'Title', 'Root/HelpPanel', 0, 8, 420, 20, 'CONTROLS', 'title_outline', 'ffb070', 1)
    label(sc, 'Text', 'Root/HelpPanel', 20, 34, 380, 200,
          'Move ........ A / D  or  Arrow keys\nJump ........ Space (again in air = double jump)\nAttack ...... J  or  Left Click\nDash ........ Shift\n'
          'Fire Strike . K  or  Right Click\nClimb ....... W / Up on vines\nSwim ........ Space / W in water\nShield Break  Q\nWind Gust ... Hold Space while falling\n'
          'Talk ........ E / Enter      Inventory  Tab / I', 'ui', 'e8dcd0')
    button(sc, 'Back', 'Root/HelpPanel', 160, 244, 100, 24, 'BACK')
    sc.save(f'{P}/Scenes/UI/PauseMenu.tscn')


def level_complete():
    sc = Scene()
    sc.node('LevelComplete', 'CanvasLayer', layer=25, script=tex(sc, 'res://Scripts/UI/LevelComplete.gd', 'Script'))
    full(sc, 'Root', 'Control', '.')
    full(sc, 'Dim', 'ColorRect', 'Root', color=Col(0.03, 0.01, 0.03, 0.75))
    ctl(sc, 'Panel', 'Panel', 'Root', 140, 30, 360, 300)
    label(sc, 'Title', 'Root/Panel', 0, 8, 360, 36, 'LEVEL COMPLETE', 'title_big', 'ffd070', 1)
    label(sc, 'Sub', 'Root/Panel', 14, 46, 332, 16, '', 'ui', 'c8b8b0', 1, wrap=True)
    sc.node('Stars', 'HBoxContainer', 'Root/Panel', margin_left=124, margin_top=70, margin_right=236, margin_bottom=104, custom_constants__separation=4)
    for i in range(3):
        sc.node('S%d' % i, 'TextureRect', 'Root/Panel/Stars', rect_min_size=V2(34, 34), expand=True, stretch_mode=6,
                texture=tex(sc, 'res://Assets/Sprites/UI/star_empty.png'))
    sc.node('Stats', 'VBoxContainer', 'Root/Panel', margin_left=50, margin_top=116, margin_right=310, margin_bottom=206, custom_constants__separation=4)
    for n, t in [('Time', 'Time'), ('Sparks', 'Sparks'), ('Enemies', 'Enemies defeated'), ('Falls', 'Falls')]:
        sc.node(n, 'HBoxContainer', 'Root/Panel/Stats')
        sc.node('Name', 'Label', 'Root/Panel/Stats/' + n, text=t, size_flags_horizontal=3)
        sc.node('Value', 'Label', 'Root/Panel/Stats/' + n, text='0', align=2, custom_colors__font_color=HexCol('ffd28a'))
    label(sc, 'Achievements', 'Root/Panel', 14, 212, 332, 40, '', 'ui', 'a8e050', 1, wrap=True)
    sc.node('Buttons', 'HBoxContainer', 'Root/Panel', margin_left=50, margin_top=262, margin_right=310, margin_bottom=286, custom_constants__separation=10, alignment=1)
    sc.node('Continue', 'Button', 'Root/Panel/Buttons', text='CONTINUE', rect_min_size=V2(110, 24))
    sc.node('Menu', 'Button', 'Root/Panel/Buttons', text='MAIN MENU', rect_min_size=V2(110, 24))
    sc.save(f'{P}/Scenes/UI/LevelComplete.tscn')


# ================================================================= MENU SCENES
def loading():
    sc = Scene()
    sc.node('LoadingScene', 'Control', anchor_right=1.0, anchor_bottom=1.0, script=tex(sc, 'res://Scripts/UI/LoadingScene.gd', 'Script'))
    full(sc, 'Bg', 'ColorRect', '.', color=HexCol('140c18'))
    embers(sc, '.', amount=30)
    texrect(sc, 'Logo', '.', 170, 24, 300, 69, tex(sc, 'res://Assets/Sprites/UI/logo.png'), stretch=6)
    sc.node('Anvil', 'Node2D', '.', position=V2(320, 196))
    sc.node('Glow', 'Sprite', 'Anvil', position=V2(18, -14), material=add_mat(sc), modulate=Col(1, 0.5, 0.2, 0.5), scale=V2(1.6, 1.6),
            texture=tex(sc, 'res://Assets/Sprites/FX/glow.png'))
    sc.node('AnvilShape', 'Polygon2D', 'Anvil', color=HexCol('4a4a56'),
            polygon=Raw('PoolVector2Array( 8, -12, 52, -12, 60, -8, 44, -6, 40, 4, 48, 12, 14, 12, 22, 4, 18, -6, 4, -8 )'))
    sc.node('AnvilTop', 'Polygon2D', 'Anvil', color=HexCol('7a7a88'), polygon=Raw('PoolVector2Array( 8, -12, 52, -12, 54, -10, 6, -10 )'))
    sc.node('Kael', 'AnimatedSprite', 'Anvil', position=V2(-6, -30), scale=V2(3, 3), frames=tex(sc, SF + 'kael.tres', 'SpriteFrames'), animation='attack', playing=True)
    sc.node('Sparks', 'CPUParticles2D', 'Anvil', position=V2(30, -14), emitting=False, amount=16, lifetime=0.5, one_shot=True,
            explosiveness=0.9, direction=V2(0, -1), spread=70.0, gravity=V2(0, 400), initial_velocity=150.0, initial_velocity_random=0.5,
            scale_amount=2.0, color=Col(1, 0.75, 0.3, 1))
    ctl(sc, 'Center', 'Control', '.', 170, 238, 300, 60)
    label(sc, 'Title', 'Center', 0, 0, 300, 16, 'LOADING', 'title_outline', 'ffb070', 1)
    ctl(sc, 'Bar', 'ProgressBar', 'Center', 0, 22, 300, 10, percent_visible=False)
    label(sc, 'Percent', 'Center', 0, 36, 300, 16, '0%', 'ui', '8a7a80', 1)
    label(sc, 'Tip', '.', 40, 314, 560, 36, 'TIP', 'ui', 'c8b8b0', 1, wrap=True)
    sc.connect('animation_finished', 'Anvil/Kael', '.', '_on_kael_animation_finished')
    sc.save(f'{P}/Scenes/UI/LoadingScene.tscn')


def intro():
    sc = Scene()
    sc.node('IntroScene', 'Control', anchor_right=1.0, anchor_bottom=1.0, script=tex(sc, 'res://Scripts/UI/IntroScene.gd', 'Script'))
    full(sc, 'Bg', 'ColorRect', '.', color=Col(0, 0, 0, 1))
    ctl(sc, 'Stage', 'Control', '.', 0, 0, 640, 360, rect_pivot_offset=V2(320, 180), mouse_filter=2)
    for i in range(3):
        texrect(sc, 'L%d' % i, 'Stage', -32, -18, 704, 396, tex(sc, 'res://Assets/Backgrounds/bg_ember_%d.png' % i), stretch=1)
    sc.node('Kael', 'AnimatedSprite', 'Stage', position=V2(190, 282), scale=V2(3, 3), frames=tex(sc, SF + 'kael.tres', 'SpriteFrames'), animation='idle', playing=True)
    embers(sc, '.', amount=30)
    texrect(sc, 'Vignette', '.', 0, 0, 640, 360, tex(sc, 'res://Assets/Sprites/FX/vignette.png'), stretch=0)
    ctl(sc, 'Top', 'ColorRect', '.', 0, 0, 640, 30, color=Col(0, 0, 0, 1), mouse_filter=2)
    ctl(sc, 'Bottom', 'ColorRect', '.', 0, 280, 640, 80, color=Col(0, 0, 0, 0.85), mouse_filter=2)
    label(sc, 'Caption', '.', 50, 288, 540, 44, '', 'ui', 'f0e8e0', 1, wrap=True)
    label(sc, 'Prompt', '.', 470, 338, 160, 16, 'SPACE  >', 'ui', 'ffb070', 2, visible=False)
    label(sc, 'SkipL', '.', 8, 334, 140, 16, 'HOLD ESC TO SKIP', 'ui', '6a5a60')
    ctl(sc, 'Skip', 'ProgressBar', '.', 8, 350, 110, 4, percent_visible=False, mouse_filter=2)
    texrect(sc, 'Logo', '.', 110, 110, 420, 96, tex(sc, 'res://Assets/Sprites/UI/logo.png'), expand=False, stretch=0)
    full(sc, 'Fade', 'ColorRect', '.', color=Col(0, 0, 0, 1), mouse_filter=2)
    sc.node('DialogueBox', parent='.', instance=tex(sc, 'res://Scenes/UI/DialogueBox.tscn', 'PackedScene'))
    sc.save(f'{P}/Scenes/UI/IntroScene.tscn')


def main_menu():
    sc = Scene()
    sc.node('MainMenu', 'Control', anchor_right=1.0, anchor_bottom=1.0, script=tex(sc, 'res://Scripts/UI/MainMenu.gd', 'Script'))
    sc.node('Scene', 'Node2D', '.')
    for i in range(3):
        sc.node('L%d' % i, 'Sprite', 'Scene', centered=False, texture=tex(sc, 'res://Assets/Backgrounds/bg_ember_%d.png' % i),
                modulate=Col(1, 1, 1, 1) if i < 2 else Col(0.7, 0.6, 0.7, 1))
    sc.node('Cliff', 'Polygon2D', 'Scene', color=HexCol('120810'),
            polygon=Raw('PoolVector2Array( 0, 268, 40, 262, 120, 266, 190, 270, 230, 290, 250, 360, 0, 360 )'))
    sc.node('CliffEdge', 'Polygon2D', 'Scene', color=HexCol('2a1418'),
            polygon=Raw('PoolVector2Array( 0, 268, 40, 262, 120, 266, 190, 270, 192, 274, 120, 270, 40, 266, 0, 272 )'))
    sc.node('Pole', 'Polygon2D', 'Scene', color=HexCol('2a1a14'), polygon=Raw('PoolVector2Array( 38, 120, 42, 120, 42, 264, 38, 264 )'))
    sc.node('Banner', 'Sprite', 'Scene', position=V2(42, 124), centered=False, scale=V2(2.5, 2.5), modulate=HexCol('a02418'),
            texture=tex(sc, 'res://Assets/Sprites/Props/banner.png'))
    sc.node('Kael', 'Sprite', 'Scene', position=V2(120, 268), offset=V2(0, -15), scale=V2(3, 3),
            texture=atlas(sc, 'res://Assets/Sprites/Player/kael_idle.png', 0, 0, 32, 32))
    embers(sc, 'Scene', amount=50)
    texrect(sc, 'Vignette', '.', 0, 0, 640, 360, tex(sc, 'res://Assets/Sprites/FX/vignette.png'), stretch=0)
    texrect(sc, 'Logo', '.', 214, 14, 420, 96, tex(sc, 'res://Assets/Sprites/UI/logo.png'), expand=False, stretch=0)
    label(sc, 'Tagline', '.', 230, 104, 390, 16, 'SIX WARDENS. ONE SHATTERED KINGDOM.', 'ui_outline', 'd8c8c0', 1)
    sc.node('Menu', 'VBoxContainer', '.', margin_left=424, margin_top=134, margin_right=600, margin_bottom=300, custom_constants__separation=3)
    for n, t in [('Play', 'PLAY'), ('Story', 'STORY'), ('Help', 'HELP'), ('Rewards', 'REWARDS'), ('About', 'ABOUT'), ('Quit', 'QUIT')]:
        sc.node(n, 'Button', 'Menu', text=t, align=0, rect_min_size=V2(0, 22), custom_fonts__font=tex(sc, FONT['title'], 'DynamicFont'))
    label(sc, 'Motto', '.', 470, 314, 160, 36, 'A KINGDOM\nFORGED AGAIN.', 'ui', '8a7a80', 2)
    label(sc, 'Footer', '.', 8, 340, 420, 16, '', 'ui', '8a7a80')
    label(sc, 'Version', '.', 8, 6, 200, 16, 'COMP706  -  GODOT 3.5', 'ui', '5a4a50')
    # Level select overlay
    full(sc, 'LevelSelect', 'Control', '.')
    full(sc, 'Dim', 'ColorRect', 'LevelSelect', color=Col(0.03, 0.01, 0.03, 0.8))
    ctl(sc, 'Panel', 'Panel', 'LevelSelect', 80, 34, 480, 292)
    label(sc, 'Title', 'LevelSelect/Panel', 0, 6, 480, 34, 'CHOOSE YOUR PATH', 'title_big', 'f4ece0', 1)
    sc.node('Grid', 'GridContainer', 'LevelSelect/Panel', margin_left=14, margin_top=46, margin_right=466, margin_bottom=240, columns=2,
            custom_constants__vseparation=6, custom_constants__hseparation=8)
    for i in range(6):
        g = 'LevelSelect/Panel/Grid'
        sc.node('L%d' % i, 'Button', g, rect_min_size=V2(222, 58))
        ctl(sc, 'Swatch', 'ColorRect', g + '/L%d' % i, 6, 8, 4, 42, color=HexCol('ff6a2a'), mouse_filter=2)
        label(sc, 'Name', g + '/L%d' % i, 16, 6, 200, 16, 'Level', 'title', 'f4ece0')
        label(sc, 'Area', g + '/L%d' % i, 16, 22, 200, 16, 'Area', 'ui', 'a89a90')
        stars_box(sc, g + '/L%d' % i, 16, 38, 14)
    button(sc, 'NewGame', 'LevelSelect/Panel', 60, 254, 170, 26, 'NEW JOURNEY')
    button(sc, 'Back', 'LevelSelect/Panel', 250, 254, 170, 26, 'BACK')
    sc.save(f'{P}/Scenes/UI/MainMenu.tscn')


def help_scene():
    sc = Scene()
    sc.node('HelpScene', 'Control', anchor_right=1.0, anchor_bottom=1.0, script=tex(sc, 'res://Scripts/UI/HelpScene.gd', 'Script'))
    bg_layers(sc, '.', 'stone', '5a5060')
    full(sc, 'Shade', 'ColorRect', '.', color=Col(0.05, 0.02, 0.05, 0.55))
    label(sc, 'Title', '.', 0, 4, 640, 34, 'HELP', 'title_big', 'f4ece0', 1)
    ctl(sc, 'Panel', 'Panel', '.', 24, 40, 592, 282)
    sc.node('Tabs', 'HBoxContainer', 'Panel', margin_left=12, margin_top=8, margin_right=580, margin_bottom=30, custom_constants__separation=6)
    for n, t in [('Controls', 'CONTROLS'), ('Play', 'HOW TO PLAY'), ('Hud', 'HUD GUIDE')]:
        sc.node(n, 'Button', 'Panel/Tabs', text=t, toggle_mode=True, rect_min_size=V2(120, 22))
    ctl(sc, 'Pages', 'Control', 'Panel', 12, 38, 568, 236)
    # Controls page
    ctl(sc, 'Controls', 'Control', 'Panel/Pages', 0, 0, 568, 236)
    rows = [('A / D  or  LEFT / RIGHT', 'Move'), ('SPACE', 'Jump  (again in mid-air: double jump)'), ('J  or  LEFT CLICK', 'Forge Hammer attack'),
            ('SHIFT', 'Dash  (invulnerable while dashing)'), ('K  or  RIGHT CLICK', 'Fire Strike  (ranged flame)'), ('W / UP on vines', 'Climb'),
            ('SPACE / W in water', 'Swim upward'), ('Q', 'Shield Break  (breaks shields + cracked stone)'), ('HOLD SPACE (falling)', 'Wind Gust glide / ride updrafts'),
            ('E / ENTER', 'Talk / continue dialogue'), ('TAB / I', 'Inventory: map, fragments, abilities'), ('ESC', 'Pause: resume, retry, controls, menu')]
    key_style = sc.sub('StyleBoxFlat', content_margin_left=4, content_margin_right=4, bg_color=HexCol('d8ccc0'),
                       border_width_bottom=2, border_color=HexCol('8a7a80'))
    sc.node('List', 'VBoxContainer', 'Panel/Pages/Controls', margin_right=568, margin_bottom=236, custom_constants__separation=1)
    for i, (k, d) in enumerate(rows):
        sc.node('R%d' % i, 'HBoxContainer', 'Panel/Pages/Controls/List', custom_constants__separation=10)
        sc.node('Key', 'Label', 'Panel/Pages/Controls/List/R%d' % i, text=k, rect_min_size=V2(190, 0), align=1,
                custom_styles__normal=key_style, custom_colors__font_color=HexCol('140c18'), custom_colors__font_color_shadow=Col(0, 0, 0, 0))
        sc.node('Desc', 'Label', 'Panel/Pages/Controls/List/R%d' % i, text=d)
    # How to play page
    ctl(sc, 'Play', 'Control', 'Panel/Pages', 0, 0, 568, 236)
    txt = ('[color=#ffb070]GOAL[/color]  Six corrupted Wardens hold the shattered forge-heart. Cross each region, defeat its Warden and reclaim the fragment it drops. The sixth Warden waits in the Throne Room.\n'
           '[color=#ffb070]HEARTS[/color]  You have 3 hearts. Hazards and pits cost one heart and return you to the last safe ledge. Lose all hearts and you rise again at the last forge brazier.\n'
           '[color=#ffb070]BRAZIERS[/color]  Touch a forge brazier to save your place and refill your hearts.\n'
           '[color=#ffb070]SPARKS & STARS[/color]  1 star for finishing, +1 for 75% of sparks, +1 for no falls OR beating par time. Stars and achievements are saved.\n'
           '[color=#ffb070]ABILITIES[/color]  Each region teaches a new power at its shard shrine: Dash, Climb, Swim, Shield Break, Wind Gust. Wardens telegraph every attack - watch for the glow, then punish.')
    ctl(sc, 'Text', 'RichTextLabel', 'Panel/Pages/Play', 0, 0, 568, 236, bbcode_enabled=True, bbcode_text=txt, text='', scroll_active=True)
    # HUD guide page
    ctl(sc, 'Hud', 'Control', 'Panel/Pages', 0, 0, 568, 236)
    H = 'Panel/Pages/Hud'
    ctl(sc, 'Screen', 'TextureRect', H, 0, 6, 300, 169, texture=tex(sc, 'res://Assets/Backgrounds/bg_ember_0.png'), expand=True, stretch_mode=1)
    ctl(sc, 'ScreenBorder', 'ReferenceRect', H, 0, 6, 300, 169, border_color=HexCol('8a6a4a'), editor_only=False)
    texrect(sc, 'Av', H, 6, 12, 14, 14, atlas(sc, 'res://Assets/Sprites/Player/kael_portrait.png', 10, 0, 46, 46))
    for i in range(3):
        texrect(sc, 'Ht%d' % i, H, 24 + i * 12, 14, 11, 10, tex(sc, 'res://Assets/Sprites/UI/heart_full.png'), expand=False, stretch=0)
    texrect(sc, 'Sh', H, 262, 12, 12, 12, atlas(sc, 'res://Assets/Sprites/Props/shard_ember.png', 0, 0, 16, 16))
    label(sc, 'ShL', H, 274, 10, 30, 16, '1/6', 'ui')
    ctl(sc, 'BossB', 'ColorRect', H, 90, 16, 120, 5, color=HexCol('e83a2a'))
    texrect(sc, 'Ab', H, 6, 152, 16, 16, tex(sc, 'res://Assets/Sprites/UI/icon_swim.png'))
    label(sc, 'AbL', H, 26, 152, 60, 16, 'Swim', 'ui')
    for n, (x, y) in enumerate([(6, 30), (262, 30), (140, 26), (40, 138), (150, 96)]):
        label(sc, 'N%d' % n, H, x, y, 16, 16, str(n + 1), 'title_outline', 'ffd040')
    label(sc, 'Legend', H, 316, 4, 252, 230,
          '1  TOP LEFT - "Am I alive?" Kael and 3 hearts, sparks and your objective.\n'
          '2  TOP RIGHT - "How far am I?" Fragments reclaimed out of six.\n'
          '3  TOP CENTRE - Warden health bar. Only shown during boss fights.\n'
          '4  BOTTOM LEFT - "What can I do?" The ability this region teaches.\n'
          '5  CENTRE - feedback messages, checkpoints and title cards.', 'ui', 'e8dcd0', wrap=True)
    button(sc, 'Back', '.', 270, 328, 100, 24, 'BACK')
    sc.save(f'{P}/Scenes/UI/HelpScene.tscn')


ABOUT = '''[center][color=#ffb070]ASHEN VOW[/color]
A 2D action platformer made with the Godot Engine (3.5) for COMP706 Game Development, Assignment Two.[/center]

[color=#ffb070]TEAM[/color]
Anurag Rasal  -  Ahmad Amarkhil  -  Ajmal Joy

[color=#ffb070]GAME[/color]
Six corrupted Wardens. One shattered forge-heart. Kael, a blacksmith's apprentice untouched by the shards, must reclaim every fragment and forge the kingdom whole again. Six levels: Forge District, Overgrown Greenhouse, Flooded Harbour, Collapsed Mountain Pass, Broken Sky-Bridges and the Shattered Throne Room (final boss).

[color=#ffb070]ART[/color]
All sprites, tilesets, backgrounds, icons, the logo and UI were created by the team for this project (pixel art drawn with our own Python/Pillow asset tools). No third-party art is used.

[color=#ffb070]MUSIC & SOUND[/color]
All 10 music tracks and 30 sound effects are original, synthesised by the team with our own Python/NumPy chiptune generator. No third-party audio is used.

[color=#ffb070]FONTS[/color]
"Alagard" and "Romulus" pixel fonts by Hewett Tsoi (pix3m) - free for personal and commercial use with credit.

[color=#ffb070]ENGINE[/color]
Godot Engine 3.5 - Copyright (c) 2014-present Godot Engine contributors, (c) 2007-2014 Juan Linietsky, Ariel Manzur. Released under the MIT licence. godotengine.org

[color=#ffb070]GAME DESIGN REFERENCES[/color]
Baron, S. (2012). Cognitive Flow: The Psychology of Great Game Design. Game Developer / Gamasutra.
Csikszentmihalyi, M. (1990). Flow: The Psychology of Optimal Experience. Harper & Row.
Lazzaro, N. (2004). Why We Play Games: Four Keys to More Emotion Without Story. XEODesign.
Hallford, N. & Hallford, J. (2001). Swords and Circuitry: A Designer's Guide to Computer Role-Playing Games. Prima Tech.
Wang, H. & Sun, C.-T. (2011). Game Reward Systems: Gaming Experiences and Social Meanings. DiGRA.

[color=#ffb070]COPYRIGHT[/color]
Ashen Vow (c) 2026 the team above. Created for educational assessment at Wintec. All original content may not be redistributed without permission.

[center]Thank you for playing.[/center]'''


def about():
    sc = Scene()
    sc.node('AboutScene', 'Control', anchor_right=1.0, anchor_bottom=1.0, script=tex(sc, 'res://Scripts/UI/AboutScene.gd', 'Script'))
    bg_layers(sc, '.', 'forge', '8a7080')
    full(sc, 'Shade', 'ColorRect', '.', color=Col(0.05, 0.02, 0.05, 0.5))
    texrect(sc, 'Logo', '.', 200, 4, 240, 55, tex(sc, 'res://Assets/Sprites/UI/logo.png'), stretch=6)
    label(sc, 'Title', '.', 0, 58, 640, 16, 'ABOUT & CREDITS', 'title_outline', 'ffb070', 1)
    ctl(sc, 'Panel', 'Panel', '.', 50, 80, 540, 240)
    ctl(sc, 'Text', 'RichTextLabel', 'Panel', 10, 8, 520, 224, bbcode_enabled=True, bbcode_text=ABOUT, text='', scroll_active=True)
    button(sc, 'Back', '.', 270, 328, 100, 24, 'BACK')
    sc.save(f'{P}/Scenes/UI/AboutScene.tscn')


def rewards():
    sc = Scene()
    sc.node('RewardsScene', 'Control', anchor_right=1.0, anchor_bottom=1.0, script=tex(sc, 'res://Scripts/UI/RewardsScene.gd', 'Script'))
    bg_layers(sc, '.', 'gale', '6a6a90')
    full(sc, 'Shade', 'ColorRect', '.', color=Col(0.05, 0.02, 0.08, 0.6))
    ctl(sc, 'Panel', 'Control', '.', 8, 6, 432, 348)
    sc.node('Header', 'Control', 'Panel', margin_right=432, margin_bottom=30)
    label(sc, 'Title', 'Panel/Header', 4, 0, 260, 34, 'ACHIEVEMENTS', 'title_big', 'f4ece0')
    label(sc, 'Count', 'Panel/Header', 240, 12, 188, 16, '0 / 12', 'ui_outline', 'ffd040', 2)
    sc.node('Grid', 'GridContainer', 'Panel', margin_top=36, margin_right=432, margin_bottom=348, columns=2,
            custom_constants__vseparation=4, custom_constants__hseparation=6)
    for i in range(12):
        g = 'Panel/Grid'
        sc.node('A%d' % i, 'Panel', g, rect_min_size=V2(213, 47))
        texrect(sc, 'Icon', g + '/A%d' % i, 4, 11, 24, 24, tex(sc, 'res://Assets/Sprites/UI/trophy_locked.png'), expand=False, stretch=0)
        label(sc, 'Title', g + '/A%d' % i, 34, 3, 176, 16, 'Title', 'title', 'ffd040')
        label(sc, 'Desc', g + '/A%d' % i, 34, 19, 177, 28, 'desc', 'ui', 'c8b8b0', wrap=True)
    ctl(sc, 'Side', 'Panel', '.', 448, 8, 184, 312)
    label(sc, 'Head', 'Side', 0, 6, 184, 16, 'BEST STARS', 'title_outline', 'ffb070', 1)
    sc.node('Levels', 'VBoxContainer', 'Side', margin_left=8, margin_top=26, margin_right=176, margin_bottom=172, custom_constants__separation=1)
    for i in range(6):
        sc.node('R%d' % i, 'HBoxContainer', 'Side/Levels')
        sc.node('Name', 'Label', 'Side/Levels/R%d' % i, text='level', size_flags_horizontal=3, clip_text=True)
        sc.node('Stars', 'HBoxContainer', 'Side/Levels/R%d' % i, custom_constants__separation=1)
        for s in range(3):
            sc.node('S%d' % s, 'TextureRect', 'Side/Levels/R%d/Stars' % i, rect_min_size=V2(12, 12), expand=True, stretch_mode=6,
                    size_flags_vertical=4, texture=tex(sc, 'res://Assets/Sprites/UI/star_empty.png'))
    label(sc, 'StatsHead', 'Side', 0, 176, 184, 16, 'LIFETIME', 'title_outline', 'ffb070', 1)
    label(sc, 'Stats', 'Side', 10, 194, 168, 116, '', 'ui', 'e8dcd0')
    button(sc, 'Back', '.', 490, 328, 100, 24, 'BACK')
    sc.save(f'{P}/Scenes/UI/RewardsScene.tscn')


def game_over():
    sc = Scene()
    sc.node('GameOverScene', 'Control', anchor_right=1.0, anchor_bottom=1.0, script=tex(sc, 'res://Scripts/UI/GameOverScene.gd', 'Script'))
    bg_layers(sc, '.', 'forge', '6a3a40')
    full(sc, 'Shade', 'ColorRect', '.', color=Col(0.1, 0.0, 0.02, 0.55))
    embers(sc, '.', amount=40, color=(1, 0.3, 0.1, 0.7))
    texrect(sc, 'Vignette', '.', 0, 0, 640, 360, tex(sc, 'res://Assets/Sprites/FX/vignette.png'), stretch=0)
    sc.node('Kael', 'Sprite', '.', position=V2(320, 120), scale=V2(3, 3), modulate=Col(0.7, 0.5, 0.5, 1),
            texture=atlas(sc, 'res://Assets/Sprites/Player/kael_hurt.png', 0, 0, 32, 32))
    label(sc, 'Title', '.', 0, 160, 640, 40, 'THE FLAME FLICKERS...', 'title_big', 'ff6a4a', 1)
    label(sc, 'Quote', '.', 60, 202, 520, 16, '', 'ui_outline', 'e8dcd0', 1)
    label(sc, 'Info', '.', 60, 220, 520, 16, '', 'ui', '8a7a80', 1)
    sc.node('Buttons', 'VBoxContainer', '.', margin_left=210, margin_top=246, margin_right=430, margin_bottom=340, custom_constants__separation=4)
    for n, t in [('Retry', 'RISE AGAIN'), ('Restart', 'RESTART LEVEL'), ('Menu', 'MAIN MENU')]:
        sc.node(n, 'Button', 'Buttons', text=t, rect_min_size=V2(0, 24), align=1)
    sc.save(f'{P}/Scenes/UI/GameOverScene.tscn')


CREDITS = '''ASHEN VOW


A KINGDOM FORGED AGAIN


DESIGN, CODE, ART & AUDIO
Anurag Rasal
Ahmad Amarkhil
Ajmal Joy


THE WARDENS
Warden of Ember
Warden of Root
Warden of Tide
Warden of Stone
Warden of Gale
Warden of the Forge-Heart


MADE WITH
Godot Engine 3.5 (MIT licence)

FONTS
Alagard & Romulus by Hewett Tsoi

ALL ART, MUSIC AND SOUND
Original work by the team


COMP706 GAME DEVELOPMENT
Wintec


Thank you for playing.'''


def end_game():
    sc = Scene()
    sc.node('EndGameScene', 'Control', anchor_right=1.0, anchor_bottom=1.0, script=tex(sc, 'res://Scripts/UI/EndGameScene.gd', 'Script'))
    bg_layers(sc, '.', 'forge')
    embers(sc, '.', amount=60, color=(1, 0.8, 0.3, 0.8))
    sc.node('Forge', 'Node2D', '.', position=V2(320, 140))
    sc.node('Light', 'Sprite', 'Forge', material=add_mat(sc), modulate=Col(1, 0.7, 0.3, 0.6), scale=V2(3, 3), texture=tex(sc, 'res://Assets/Sprites/FX/glow.png'))
    sc.node('Shards', 'Node2D', 'Forge')
    for r in REGIONS:
        sc.node(r.capitalize(), 'AnimatedSprite', 'Forge/Shards', scale=V2(2, 2), frames=tex(sc, SF + 'shard_%s.tres' % r, 'SpriteFrames'), playing=True)
    sc.node('Heart', 'AnimatedSprite', 'Forge', scale=V2(1, 1), frames=tex(sc, SF + 'shard_forge.tres', 'SpriteFrames'), playing=True)
    sc.node('Glow', 'CPUParticles2D', 'Forge', emitting=False, amount=60, lifetime=2.0, emission_shape=1, emission_sphere_radius=10.0,
            spread=180.0, gravity=V2(0, -20), initial_velocity=40.0, initial_velocity_random=0.6, scale_amount=2.0, color=Col(1, 0.8, 0.4, 0.9))
    label(sc, 'Title', '.', 0, 236, 640, 40, 'A KINGDOM FORGED AGAIN', 'title_big', 'ffd070', 1)
    ctl(sc, 'Results', 'Panel', '.', 300, 50, 320, 230)
    label(sc, 'Head', 'Results', 0, 10, 320, 16, 'THE FORGE BURNS AGAIN', 'title_outline', 'ffb070', 1)
    label(sc, 'Rank', 'Results', 0, 34, 320, 16, 'RANK', 'title', 'ffd040', 1)
    label(sc, 'Stats', 'Results', 30, 62, 260, 160, '', 'ui', 'e8dcd0')
    sc.node('Buttons', 'HBoxContainer', '.', margin_left=300, margin_top=292, margin_right=620, margin_bottom=316, custom_constants__separation=8, alignment=1)
    for n, t in [('Rewards', 'REWARDS'), ('Credits', 'CREDITS'), ('Menu', 'MAIN MENU')]:
        sc.node(n, 'Button', 'Buttons', text=t, rect_min_size=V2(98, 24))
    label(sc, 'Credits', '.', 0, 360, 640, 900, CREDITS, 'title_outline', 'f4ece0', 1)
    sc.node('DialogueBox', parent='.', instance=tex(sc, 'res://Scenes/UI/DialogueBox.tscn', 'PackedScene'))
    sc.save(f'{P}/Scenes/UI/EndGameScene.tscn')


if __name__ == '__main__':
    player(); projectile(); enemies(); bosses(); objects()
    hud(); dialogue(); pause_menu(); level_complete()
    loading(); intro(); main_menu(); help_scene(); about(); rewards(); game_over(); end_game()
    print('scenes ok')
