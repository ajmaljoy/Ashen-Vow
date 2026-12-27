tool
extends Node2D
# Draws an animated strip of 16px tiles (lava, water, vines) of any size.
# Row 0 uses the surface frame (top 16px of the sheet), lower rows the body.

export var texture: Texture
export var size_tiles = Vector2(4, 2)
export var frames = 4
export var fps = 6.0
export var surface_only_top = true
export var vertical = false

var _f = 0
var _t = 0.0


func _process(delta):
	if frames <= 1:
		return
	_t += delta
	if _t >= 1.0 / fps:
		_t = 0.0
		_f = (_f + 1) % frames
		update()


func _draw():
	if texture == null:
		return
	var fw = texture.get_width() / max(1, frames)
	var fh = texture.get_height()
	for y in range(int(size_tiles.y)):
		for x in range(int(size_tiles.x)):
			var src
			if vertical:
				src = Rect2(_f * fw, 0, 16, 16)
			elif fh >= 32:
				src = Rect2(_f * fw, 0 if (y == 0 or not surface_only_top) else 16, 16, 16)
			else:
				src = Rect2(_f * fw, 0, 16, 16)
			draw_texture_rect_region(texture, Rect2(x * 16, y * 16, 16, 16), src)
