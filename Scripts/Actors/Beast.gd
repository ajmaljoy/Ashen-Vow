extends "res://Scripts/Actors/Enemy.gd"
# Charging beast (Cinder Hound, Venom-Stag, Rock-Boar, Glass-Wolf).
# Clear tell (shudder) before a fast charge: the player learns to dash or jump.

export var walk_speed = 30.0
export var charge_speed = 210.0

var _mode = "walk"
var _t = 0.0


func ai(delta):
	velocity.y = min(velocity.y + gravity * delta, 400)
	var d = player_dist()
	_t -= delta
	match _mode:
		"walk":
			sprite.speed_scale = 0.6
			velocity.x = facing * walk_speed
			if is_on_wall() or (is_on_floor() and edge_ahead()):
				facing = -facing
			if abs(d.x) < 160 and abs(d.y) < 26 and _t <= 0:
				facing = int(sign(d.x)) if d.x != 0 else facing
				_mode = "tell"
				_t = 0.4
		"tell":
			velocity.x = 0
			sprite.offset.x = (randi() % 3) - 1
			if _t <= 0:
				sprite.offset.x = 0
				_mode = "charge"
				_t = 1.1
				AudioManager.play_sfx("dash", 0.2, -8)
		"charge":
			sprite.speed_scale = 1.8
			velocity.x = facing * charge_speed
			if _t <= 0 or is_on_wall() or (is_on_floor() and edge_ahead()):
				_mode = "walk"
				_t = 0.9
				velocity.x = 0
	velocity = move_and_slide(velocity, Vector2.UP)
