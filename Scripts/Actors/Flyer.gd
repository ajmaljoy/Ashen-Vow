extends "res://Scripts/Actors/Enemy.gd"
# Flying / swimming enemy (Cinder Bat, Riptide Eel, Storm-Hawk, Ember Wisp).
# Hovers on a sine path, then swoops at the player when close.

export var hover_range = 28.0
export var swoop_speed = 150.0

var home = Vector2.ZERO
var _mode = "hover"
var _t = 0.0
var _phase = 0.0
var _swoop_dir = Vector2.ZERO


func _ready():
	home = global_position
	_phase = randf() * 6.28
	gravity = 0


func ai(delta):
	_phase += delta
	_t -= delta
	var d = player_dist()
	match _mode:
		"hover":
			var target = home + Vector2(sin(_phase * 0.8) * hover_range, sin(_phase * 2.0) * 6)
			velocity = (target - global_position) * 3.0
			if d.length() < 130 and _t <= 0:
				_mode = "swoop"
				_t = 0.9
				_swoop_dir = (d + Vector2(0, -10)).normalized()
				AudioManager.play_sfx("wind", 0.2, -14)
		"swoop":
			velocity = _swoop_dir * swoop_speed
			if _t <= 0:
				_mode = "return"
				_t = 1.6
		"return":
			velocity = (home - global_position).normalized() * 70
			if global_position.distance_to(home) < 6 or _t <= 0:
				_mode = "hover"
				_t = 1.0
	if abs(velocity.x) > 5:
		facing = int(sign(velocity.x))
	global_position += velocity * delta
