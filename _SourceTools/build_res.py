"""Writes project.godot and shared resources (fonts, theme, tilesets, sprite frames, audio buses)."""
import os, sys
from tscn import *

P = sys.argv[1]
REGIONS = ['ember', 'root', 'tide', 'stone', 'gale', 'forge']

# ------------------------------------------------------------ project.godot
def key(sc, uni=0):
    return ('Object(InputEventKey,"resource_local_to_scene":false,"resource_name":"","device":0,"alt":false,"shift":false,'
            '"control":false,"meta":false,"command":false,"pressed":false,"scancode":%d,"physical_scancode":0,"unicode":%d,"echo":false,"script":null)' % (sc, uni))
def mouse(b):
    return ('Object(InputEventMouseButton,"resource_local_to_scene":false,"resource_name":"","device":0,"alt":false,"shift":false,'
            '"control":false,"meta":false,"command":false,"button_mask":0,"position":Vector2( 0, 0 ),"global_position":Vector2( 0, 0 ),'
            '"factor":1.0,"button_index":%d,"pressed":false,"doubleclick":false,"script":null)' % b)
def joyb(b):
    return 'Object(InputEventJoypadButton,"resource_local_to_scene":false,"resource_name":"","device":0,"button_index":%d,"pressure":0.0,"pressed":false,"script":null)' % b
def joya(a, v):
    return 'Object(InputEventJoypadMotion,"resource_local_to_scene":false,"resource_name":"","device":0,"axis":%d,"axis_value":%s,"script":null)' % (a, v)

K = dict(A=65, D=68, W=87, S=83, J=74, K=75, Q=81, E=69, I=73, SPACE=32, ESC=16777217, TAB=16777218, ENTER=16777221,
         SHIFT=16777237, LEFT=16777231, UP=16777232, RIGHT=16777233, DOWN=16777234, F9=16777252, F10=16777253, Z=90, X=88, C=67)
actions = {
    'move_left': [key(K['A']), key(K['LEFT']), joya(0, '-1.0'), joyb(14)],
    'move_right': [key(K['D']), key(K['RIGHT']), joya(0, '1.0'), joyb(15)],
    'move_up': [key(K['W']), key(K['UP']), joya(1, '-1.0'), joyb(12)],
    'move_down': [key(K['S']), key(K['DOWN']), joya(1, '1.0'), joyb(13)],
    'jump': [key(K['SPACE'], 32), key(K['Z']), joyb(0)],
    'attack': [key(K['J']), key(K['X']), mouse(1), joyb(2)],
    'fire_strike': [key(K['K']), key(K['C']), mouse(2), joyb(3)],
    'dash': [key(K['SHIFT']), joyb(5), joyb(7)],
    'shield_break': [key(K['Q']), joyb(4), joyb(6)],
    'interact': [key(K['E']), key(K['ENTER']), joyb(1)],
    'pause': [key(K['ESC']), joyb(11)],
    'inventory': [key(K['TAB']), key(K['I']), joyb(10)],
    'debug_boss': [key(K['F9'])],
    'debug_win': [key(K['F10'])],
}
inp = []
for a, evs in actions.items():
    inp.append('%s={\n"deadzone": 0.5,\n"events": [ %s ]\n}' % (a, ', '.join(evs)))

project = '''; Engine configuration file.
; Ashen Vow - COMP706 Assignment Two (Godot 3.5.x)

config_version=4

[application]

config/name="Ashen Vow"
config/description="Six Wardens. One shattered kingdom. A 2D action platformer made in Godot."
run/main_scene="res://Scenes/UI/LoadingScene.tscn"
boot_splash/image="res://Assets/Sprites/UI/splash.png"
boot_splash/bg_color=Color( 0.0784314, 0.0470588, 0.0941176, 1 )
config/icon="res://icon.png"

[autoload]

GameState="*res://Scripts/Autoload/GameState.gd"
AudioManager="*res://Scripts/Autoload/AudioManager.gd"
SceneManager="*res://Scripts/Autoload/SceneManager.gd"

[display]

window/size/width=640
window/size/height=360
window/size/test_width=1280
window/size/test_height=720
window/stretch/mode="viewport"
window/stretch/aspect="keep"

[gui]

common/drop_mouse_on_gui_input_disabled=true
theme/custom="res://Resources/theme.tres"

[input]

%s

[layer_names]

2d_physics/layer_1="world"
2d_physics/layer_2="player"
2d_physics/layer_3="enemies"
2d_physics/layer_4="player_attacks"
2d_physics/layer_5="enemy_attacks"
2d_physics/layer_6="pickups"

[physics]

common/enable_pause_aware_picking=true
2d/default_gravity=900

[rendering]

quality/driver/driver_name="GLES2"
vram_compression/import_etc=true
vram_compression/import_etc2=false
2d/snapping/use_gpu_pixel_snap=true
environment/default_clear_color=Color( 0.0784314, 0.0470588, 0.0941176, 1 )
environment/default_environment="res://default_env.tres"
''' % '\n'.join(inp)
project += '\n[importer_defaults]' + '\n\ntexture={\n"compress/bptc_ldr": 0,\n"compress/hdr_mode": 0,\n"compress/lossy_quality": 0.7,\n"compress/mode": 0,\n"compress/normal_map": 0,\n"detect_3d": false,\n"flags/anisotropic": false,\n"flags/filter": false,\n"flags/mipmaps": false,\n"flags/repeat": 0,\n"flags/srgb": 2,\n"process/HDR_as_SRGB": false,\n"process/fix_alpha_border": true,\n"process/invert_color": false,\n"process/normal_map_invert_y": false,\n"process/premult_alpha": false,\n"size_limit": 0,\n"stream": false,\n"svg/scale": 1.0\n}\nogg_vorbis={\n"loop": true,\n"loop_offset": 0\n}\n'
open(f'{P}/project.godot', 'w').write(project)

open(f'{P}/default_env.tres', 'w').write('''[gd_resource type="Environment" load_steps=2 format=2]

[sub_resource type="ProceduralSky" id=1]

[resource]
background_mode = 2
background_sky = SubResource( 1 )
''')

open(f'{P}/default_bus_layout.tres', 'w').write('''[gd_resource type="AudioBusLayout" format=2]

[resource]
bus/1/name = "Music"
bus/1/solo = false
bus/1/mute = false
bus/1/bypass_fx = false
bus/1/volume_db = -4.0
bus/1/send = "Master"
bus/2/name = "SFX"
bus/2/solo = false
bus/2/mute = false
bus/2/bypass_fx = false
bus/2/volume_db = 0.0
bus/2/send = "Master"
''')

# ------------------------------------------------------------ fonts
def dfont(name, ttf, size, outline=0, oc='#140c18'):
    r = Res('DynamicFont')
    fd = r.sub('DynamicFontData', font_path='res://Assets/Fonts/%s.ttf' % ttf)
    r.set('size', size)
    if outline:
        r.set('outline_size', outline)
        r.set('outline_color', HexCol(oc))
    r.set('font_data', fd)
    r.save(f'{P}/Resources/Fonts/{name}.tres')

dfont('ui', 'romulus', 16)
dfont('ui_outline', 'romulus', 16, 1)
dfont('title', 'alagard', 16)
dfont('title_outline', 'alagard', 16, 1)
dfont('title_big', 'alagard', 32, 2)
dfont('title_huge', 'alagard', 48, 2)

# ------------------------------------------------------------ theme
th = Res('Theme')
f_ui = th.ext_res('res://Resources/Fonts/ui.tres', 'DynamicFont')
f_title = th.ext_res('res://Resources/Fonts/title.tres', 'DynamicFont')
def sbf(bg, border=None, bw=1, exp=0, cr=0, a=1.0, ml=6, mt=3, shadow=False):
    d = dict(content_margin_left=ml, content_margin_right=ml, content_margin_top=mt, content_margin_bottom=mt,
             bg_color=HexCol(bg, a))
    if border:
        d.update(border_width_left=bw, border_width_top=bw, border_width_right=bw, border_width_bottom=bw, border_color=HexCol(border))
    if cr:
        d.update(corner_radius_top_left=cr, corner_radius_top_right=cr, corner_radius_bottom_right=cr, corner_radius_bottom_left=cr)
    if shadow:
        d.update(shadow_color=Col(0, 0, 0, 0.45), shadow_size=4)
    return th.sub('StyleBoxFlat', **d)
btn_n = sbf('1c141e', None, a=0.0)
btn_h = th.sub('StyleBoxFlat', content_margin_left=10, content_margin_right=6, content_margin_top=3, content_margin_bottom=3,
               bg_color=HexCol('a02418', 0.95), border_width_left=3, border_color=HexCol('ff8a3a'))
btn_p = sbf('701810', 'ff8a3a')
btn_d = sbf('1c141e', None, a=0.0)
panel = sbf('120c16', '6a4a3a', 1, a=0.92, ml=8, mt=6, shadow=True)
panel2 = sbf('1e1620', '8a6a4a', 1, a=0.96, ml=8, mt=6)
pb_bg = sbf('1a0e12', '000000', 1, ml=0, mt=0)
pb_fg = th.sub('StyleBoxFlat', bg_color=HexCol('e83a2a'), border_width_bottom=2, border_color=HexCol('8a1a10'))
sl = th.sub('StyleBoxFlat', content_margin_top=2, content_margin_bottom=2, bg_color=HexCol('3a2a34'))
sl_area = th.sub('StyleBoxFlat', content_margin_top=2, content_margin_bottom=2, bg_color=HexCol('ff8a3a'))
tab_fg = th.sub('StyleBoxFlat', content_margin_left=8, content_margin_right=8, content_margin_top=3, content_margin_bottom=3,
                bg_color=HexCol('1e1620'), border_width_bottom=2, border_color=HexCol('5aa0ff'))
tab_bg = th.sub('StyleBoxFlat', content_margin_left=8, content_margin_right=8, content_margin_top=3, content_margin_bottom=3,
                bg_color=HexCol('120c16', 0.0))
empty = th.sub('StyleBoxEmpty')
th.set('default_font', f_ui)
for k, v in [('Button/colors/font_color', HexCol('d8ccc0')), ('Button/colors/font_color_hover', HexCol('ffffff')),
             ('Button/colors/font_color_pressed', HexCol('ffe0a0')), ('Button/colors/font_color_disabled', HexCol('5a4a50')),
             ('Button/colors/font_color_focus', HexCol('ffffff')),
             ('Button/fonts/font', f_ui), ('Button/styles/normal', btn_n), ('Button/styles/hover', btn_h),
             ('Button/styles/pressed', btn_p), ('Button/styles/focus', btn_h), ('Button/styles/disabled', btn_d),
             ('CheckBox/colors/font_color', HexCol('d8ccc0')), ('CheckBox/styles/normal', empty), ('CheckBox/styles/hover', empty),
             ('CheckBox/styles/focus', empty), ('CheckBox/styles/pressed', empty), ('CheckBox/styles/hover_pressed', empty),
             ('Label/colors/font_color', HexCol('e8dcd0')), ('Label/colors/font_color_shadow', Col(0, 0, 0, 0.6)),
             ('Label/constants/shadow_offset_x', 1), ('Label/constants/shadow_offset_y', 1), ('Label/fonts/font', f_ui),
             ('Panel/styles/panel', panel), ('PanelContainer/styles/panel', panel),
             ('ProgressBar/styles/bg', pb_bg), ('ProgressBar/styles/fg', pb_fg), ('ProgressBar/fonts/font', f_ui),
             ('HSlider/styles/slider', sl), ('HSlider/styles/grabber_area', sl_area), ('HSlider/styles/grabber_area_highlight', sl_area),
             ('RichTextLabel/colors/default_color', HexCol('e8dcd0')), ('RichTextLabel/fonts/normal_font', f_ui),
             ('RichTextLabel/fonts/bold_font', f_title), ('RichTextLabel/styles/normal', empty), ('RichTextLabel/styles/focus', empty),
             ('ScrollContainer/styles/bg', empty),
             ('TabContainer/styles/panel', panel2), ('TabContainer/styles/tab_fg', tab_fg), ('TabContainer/styles/tab_bg', tab_bg),
             ('TabContainer/colors/font_color_fg', HexCol('ffffff')), ('TabContainer/colors/font_color_bg', HexCol('8a7a80')),
             ('TabContainer/fonts/font', f_title),
             ('TooltipPanel/styles/panel', panel2)]:
    th.set(k, v)
th.save(f'{P}/Resources/theme.tres')

# ------------------------------------------------------------ tilesets
for r in REGIONS:
    ts = Res('TileSet')
    tex = ts.ext_res('res://Assets/Tiles/tiles_%s.png' % r, 'Texture')
    full = ts.sub('ConvexPolygonShape2D', points=Raw('PoolVector2Array( 0, 0, 16, 0, 16, 16, 0, 16 )'))
    plank = ts.sub('ConvexPolygonShape2D', points=Raw('PoolVector2Array( 0, 0, 16, 0, 16, 5, 0, 5 )'))
    names = ['fill', 'top', 'top_left', 'top_right', 'left', 'right', 'pillar', 'plank', 'backwall', 'cracked', 'spikes', 'deep']
    for i, nm in enumerate(names):
        x, y = (i % 8) * 16, (i // 8) * 16
        pre = '%d/' % i
        ts.set(pre + 'name', nm)
        ts.set(pre + 'texture', tex)
        ts.set(pre + 'tex_offset', V2(0, 0))
        ts.set(pre + 'modulate', Col(1, 1, 1, 1))
        ts.set(pre + 'region', R2(x, y, 16, 16))
        ts.set(pre + 'tile_mode', 0)
        ts.set(pre + 'occluder_offset', V2(0, 0))
        ts.set(pre + 'navigation_offset', V2(0, 0))
        ts.set(pre + 'shape_offset', V2(0, 0))
        ts.set(pre + 'shape_transform', Raw('Transform2D( 1, 0, 0, 1, 0, 0 )'))
        solid = nm not in ('backwall', 'spikes', 'cracked')
        if solid:
            shp = plank if nm == 'plank' else full
            ow = nm == 'plank'
            ts.set(pre + 'shape', shp)
            ts.set(pre + 'shape_one_way', ow)
            ts.set(pre + 'shape_one_way_margin', 4.0 if ow else 0.0)
            ts.set(pre + 'shapes', Raw('[ {\n"autotile_coord": Vector2( 0, 0 ),\n"one_way": %s,\n"one_way_margin": %s,\n"shape": %s,\n"shape_transform": Transform2D( 1, 0, 0, 1, 0, 0 )\n} ]' % ('true' if ow else 'false', '4.0' if ow else '1.0', shp)))
        else:
            ts.set(pre + 'shape_one_way', False)
            ts.set(pre + 'shape_one_way_margin', 0.0)
            ts.set(pre + 'shapes', Raw('[  ]'))
        ts.set(pre + 'z_index', 0)
    ts.save(f'{P}/Resources/TileSets/tiles_{r}.tres')

# ------------------------------------------------------------ sprite frames
os.makedirs(f'{P}/Resources/SpriteFrames', exist_ok=True)
def frames_res(out, anims):
    """anims: list of (name, sheet_path, fw, fh, frame_list, fps, loop)"""
    r = Res('SpriteFrames')
    alist = []
    for (name, sheet, fw, fh, fl, fps, loop) in anims:
        tex = r.ext_res(sheet, 'Texture')
        fr = []
        for i in fl:
            fr.append(r.sub('AtlasTexture', atlas=tex, region=R2(i * fw, 0, fw, fh)))
        alist.append({'frames': fr, 'loop': loop, 'name': name, 'speed': float(fps)})
    r.set('animations', alist)
    r.save(out)

pl = 'res://Assets/Sprites/Player/kael_%s.png'
frames_res(f'{P}/Resources/SpriteFrames/kael.tres', [
    ('idle', pl % 'idle', 32, 32, [0, 1, 2, 3], 4, True), ('run', pl % 'run', 32, 32, range(6), 12, True),
    ('jump', pl % 'jump', 32, 32, [0], 1, True), ('fall', pl % 'fall', 32, 32, [0], 1, True),
    ('attack', pl % 'attack', 32, 32, [0, 1, 2], 16, False), ('dash', pl % 'dash', 32, 32, [0], 1, True),
    ('climb', pl % 'climb', 32, 32, [0, 1], 6, True), ('swim', pl % 'swim', 32, 32, [0, 1], 5, True),
    ('glide', pl % 'glide', 32, 32, [0], 1, True), ('hurt', pl % 'hurt', 32, 32, [0], 1, True),
    ('smash', pl % 'attack', 32, 32, [0, 0, 1, 2, 2], 10, False)])
en = 'res://Assets/Sprites/Enemies/%s_%s.png'
for r in REGIONS:
    frames_res(f'{P}/Resources/SpriteFrames/{r}_soldier.tres', [
        ('walk', en % (r, 'soldier'), 32, 32, [0, 1, 2, 3], 6, True), ('windup', en % (r, 'soldier'), 32, 32, [4], 1, True),
        ('strike', en % (r, 'soldier'), 32, 32, [5], 1, True)])
    frames_res(f'{P}/Resources/SpriteFrames/{r}_thrower.tres', [
        ('idle', en % (r, 'thrower'), 32, 32, [0], 1, True), ('throw', en % (r, 'thrower'), 32, 32, [1, 2], 6, False)])
    frames_res(f'{P}/Resources/SpriteFrames/{r}_beast.tres', [
        ('run', en % (r, 'beast'), 32, 32, [0, 1, 2, 3], 8, True)])
    frames_res(f'{P}/Resources/SpriteFrames/{r}_flyer.tres', [
        ('fly', en % (r, 'flyer'), 32, 32, [0, 1, 2, 1], 10, True)])
    frames_res(f'{P}/Resources/SpriteFrames/{r}_proj.tres', [
        ('default', en % (r, 'proj'), 16, 16, [0, 1, 2], 10, True)])
    sz = 96 if r == 'forge' else 80
    b = 'res://Assets/Sprites/Bosses/%s_boss.png' % r
    frames_res(f'{P}/Resources/SpriteFrames/{r}_boss.tres', [
        ('idle', b, sz, sz, [0, 1, 2, 3], 5, True), ('windup', b, sz, sz, [4], 1, True), ('slam', b, sz, sz, [5], 1, True)])
frames_res(f'{P}/Resources/SpriteFrames/player_firestrike.tres', [
    ('default', 'res://Assets/Sprites/FX/player_firestrike.png', 16, 16, [0, 1, 2], 12, True)])
print('resources ok')
