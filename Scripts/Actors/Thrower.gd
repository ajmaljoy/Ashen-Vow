extends "res://Scripts/Actors/Enemy.gd"
# Ranged enemy (Forge-Thrower, Thorn-Slinger, Harpoon-Marine, Rock-Cannoneer,
# Wind-Lancer). Stands its ground and lobs element projectiles at Kael.

export var projectile_frames: SpriteFrames
export var throw_range = 230.0
export var cooldown = 2.2
export var arc = true
export var projectile_speed = 150.0
export var push = false

var _cd = 1.0
var _throwing = 0.0


func ai(delta):
	velocity.y = min(velocity.y + gravity * delta, 400)
	velocity.x = move_toward(velocity.x, 0, 400 * delta)
	var d = player_dist()
	_cd -= delta
	_throwing -= delta
	if abs(d.x) < throw_range and abs(d.y) < 140:
		facing = int(sign(d.x)) if d.x != 0 else facing
		if _cd <= 0:
			_cd = cooldown
			_throwing = 0.35
			sprite.play("throw")
			yield(get_tree().create_timer(0.25, false), "timeout")
			if not dead and is_inside_tree():
				_throw()
	if _throwing <= 0 and sprite.animation != "idle":
		sprite.play("idle")
	velocity = move_and_slide(velocity, Vector2.UP)


func _throw():
	var p = preload("res://Scenes/Actors/Projectile.tscn").instance()
	p.frames = projectile_frames
	var start = global_position + Vector2(facing * 8, -24)
	p.global_position = start
	var target = player.global_position + Vector2(0, -12) if player else start + Vector2(facing * 100, 0)
	if arc:
		var t = clamp(abs(target.x - start.x) / 140.0, 0.5, 1.3)
		p.grav = 500.0
		p.velocity = Vector2((target.x - start.x) / t, (target.y - start.y) / t - 0.5 * p.grav * t)
	else:
		p.velocity = (target - start).normalized() * projectile_speed
	p.push = push
	get_parent().add_child(p)
	AudioManager.play_sfx("shoot", 0.15, -6)
