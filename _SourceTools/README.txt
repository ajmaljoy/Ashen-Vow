Ashen Vow - source tools (ignored by Godot via .gdignore)

These Python scripts generated the game's original assets and scenes:
  kael.py, enemies.py, world.py   - pixel art (player, enemies, bosses, tiles, backgrounds, props, UI, logo)
  audio.py                        - chiptune music loops and sound effects (NumPy synthesis)
  levels.py + levelkit.py         - level layouts, reachability checker and .tscn exporter
  scenes.py, build_res.py         - UI / actor scenes, theme, tilesets, sprite frames
Requires Python 3 with Pillow and NumPy (ffmpeg for .ogg encoding).
