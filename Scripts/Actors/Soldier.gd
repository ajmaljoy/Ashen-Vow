extends "res://Scripts/Actors/Enemy.gd"
# Melee soldier: patrols, telegraphs with a wind-up, then strikes.
# Shield-Bearer variant (Stone) blocks frontal hits - only Shield Break or
# attacks from behind get through (teaches the level's new ability).

export var walk_speed = 38.0
export var shielded = false

var _mode = "walk"
var _t = 0.0
onready var strike_area = $StrikeArea


func blocks_hit(from, kind):
	if not shielded or kind == "smash":
		return false
	return sign(from.x - global_position.x) == facing


func ai(delta):
	velocity.y = min(velocity.y + gravity * delta, 400)
	var d = player_dist()
	_t -= delta
	match _mode:
		"walk":
			sprite.play("walk")
			velocity.x = facing * walk_speed
			if is_on_wall() or (is_on_floor() and edge_ahead()):
				facing = -facing
			if abs(d.x) < 150 and abs(d.y) < 30:
				facing = int(sign(d.x)) if d.x != 0 else facing
			if abs(d.x) < 38 and abs(d.y) < 24 and sign(d.x) == facing:
				_mode = "windup"
				_t = 0.45
		"windup":
			velocity.x = 0
			sprite.play("windup")
			if _t <= 0:
				_mode = "strike"
				_t = 0.3
				AudioManager.play_sfx("swing", 0.1, -4)
				strike_area.scale.x = facing
				for b in strike_area.get_overlapping_bodies():
					if b.is_in_group("player"):
						b.take_damage(1, global_position)
		"strike":
			velocity.x = facing * 30
			sprite.play("strike")
			if _t <= 0:
				_mode = "walk"
				_t = 0.6
	velocity = move_and_slide(velocity, Vector2.UP)
