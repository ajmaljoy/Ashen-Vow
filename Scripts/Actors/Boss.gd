extends KinematicBody2D
# ---------------------------------------------------------------------------
# Warden boss. Each Warden picks from a set of telegraphed attack patterns.
# Every attack has a readable wind-up (pose + flash + sound) so the player
# can learn it - challenge rises in phase 2 (below 50% health).
# The Forge-Heart Warden uses every pattern and cycles all element colours.
# ---------------------------------------------------------------------------

signal health_changed(hp, max_hp)
signal phase_changed(phase)
signal defeated

const PROJ = preload("res://Scenes/Actors/Projectile.tscn")

export var boss_name = "Warden of Ember"
export var max_hp = 14
export var patterns = ["slam", "volley", "charge"]
export var projectile_frames: SpriteFrames
export var extra_frames = []          # final boss: cycles element projectiles
export var minion_scene: PackedScene
export var walk_speed = 45.0
export var final_boss = false
export var arena_left = 0.0
export var arena_right = 1000.0
export var arena_top = 0.0

var hp = 14
var active = false
var dead = false
var phase = 1
var facing = -1
var velocity = Vector2.ZERO
var _busy = false
var _last = ""
var _charging = false
var _contact_t = 0.0
var _invuln = 0.0
var player = null
var _proj_i = 0

onready var sprite = $Sprite
onready var hitbox = $Hitbox


func _ready():
	hp = max_hp
	add_to_group("boss")
	sprite.material = sprite.material.duplicate()
	sprite.play("idle")


func activate():
	active = true
	emit_signal("health_changed", hp, max_hp)
	_think()


func _physics_process(delta):
	if dead:
		return
	if player == null:
		var ps = get_tree().get_nodes_in_group("player")
		if ps.size():
			player = ps[0]
	_invuln -= delta
	_contact_t -= delta
	velocity.y = min(velocity.y + 900 * delta, 500)
	if not _busy and active and player:
		var dx = player.global_position.x - global_position.x
		facing = int(sign(dx)) if abs(dx) > 4 else facing
	velocity = move_and_slide(velocity, Vector2.UP)
	global_position.x = clamp(global_position.x, arena_left + 30, arena_right - 30)
	sprite.flip_h = facing > 0
	if active and _contact_t <= 0:
		for b in hitbox.get_overlapping_bodies():
			if b.is_in_group("player"):
				b.take_damage(1, global_position)
				_contact_t = 0.6


# ------------------------------------------------------------------ AI loop
func _think():
	while active and not dead and is_inside_tree():
		var wait = 1.3 if phase == 1 else 0.8
		if final_boss:
			wait = [1.2, 0.9, 0.6][phase - 1]
		yield(_wait(wait), "timeout")
		if dead or not is_inside_tree():
			return
		var options = patterns.duplicate()
		if options.size() > 1:
			options.erase(_last)
		var p = options[randi() % options.size()]
		_last = p
		_busy = true
		match p:
			"slam":
				yield(_slam(), "completed")
			"volley":
				yield(_volley(), "completed")
			"rain":
				yield(_rain(), "completed")
			"charge":
				yield(_charge(), "completed")
			"summon":
				yield(_summon(), "completed")
		_busy = false
		if not dead:
			sprite.play("idle")


func _wait(t):
	return get_tree().create_timer(t, false)


func _telegraph(t, anim = "windup"):
	sprite.play(anim)
	_flash(Color(1, 0.9, 0.5), 0.6)
	AudioManager.play_sfx("boss_roar", 0.1, -12)
	yield(_wait(t), "timeout")


func _next_frames():
	if extra_frames.size() > 0:
		_proj_i = (_proj_i + 1) % extra_frames.size()
		return extra_frames[_proj_i]
	return projectile_frames


func _slam():
	# Walk toward the player, raise fists, slam: shockwaves run along the floor.
	var t = 0.0
	while t < 0.9 and player and abs(player.global_position.x - global_position.x) > 50:
		velocity.x = facing * walk_speed * (1.5 if phase > 1 else 1.0)
		t += get_physics_process_delta_time()
		yield(get_tree(), "physics_frame")
	velocity.x = 0
	yield(_telegraph(0.6 if phase == 1 else 0.42), "completed")
	sprite.play("slam")
	AudioManager.play_sfx("boss_slam")
	get_tree().call_group("camera", "shake", 7.0, 0.4)
	var waves = 1 if phase == 1 else 2
	for w in range(waves):
		for d in [-1, 1]:
			var p = PROJ.instance()
			p.frames = _next_frames()
			p.ground_wave = true
			p.velocity = Vector2(d * 170, 0)
			p.global_position = global_position + Vector2(d * 30, -8)
			p.scale = Vector2(1.6, 1.6)
			p.life = 3.0
			get_parent().add_child(p)
		yield(_wait(0.35), "timeout")
	yield(_wait(0.4), "timeout")


func _volley():
	yield(_telegraph(0.5), "completed")
	sprite.play("slam")
	var n = 3 if phase == 1 else 5
	if final_boss and phase == 3:
		n = 7
	var aim = Vector2(facing, -0.2).normalized()
	if player:
		aim = (player.global_position + Vector2(0, -12) - (global_position + Vector2(0, -50))).normalized()
	for i in range(n):
		var p = PROJ.instance()
		p.frames = _next_frames()
		var ang = (i - (n - 1) / 2.0) * 0.22
		p.velocity = aim.rotated(ang) * (150 if phase == 1 else 180)
		p.global_position = global_position + Vector2(facing * 20, -50)
		get_parent().add_child(p)
	AudioManager.play_sfx("shoot", 0.1)
	yield(_wait(0.6), "timeout")


func _rain():
	yield(_telegraph(0.5), "completed")
	var n = 6 if phase == 1 else 9
	var xs = []
	for i in range(n):
		xs.append(rand_range(arena_left + 24, arena_right - 24))
	if player:
		xs[0] = player.global_position.x
	# warning markers (fair telegraph)
	var markers = []
	for x in xs:
		var m = Sprite.new()
		m.texture = preload("res://Assets/Sprites/FX/dot.png")
		m.scale = Vector2(3, 1)
		m.modulate = Color(1, 0.3, 0.2, 0.9)
		m.global_position = Vector2(x, global_position.y - 2)
		get_parent().add_child(m)
		markers.append(m)
	yield(_wait(0.7), "timeout")
	for i in range(xs.size()):
		var p = PROJ.instance()
		p.frames = _next_frames()
		p.velocity = Vector2(0, 60)
		p.grav = 380
		p.global_position = Vector2(xs[i], arena_top + 8)
		get_parent().add_child(p)
		markers[i].queue_free()
		yield(_wait(0.08), "timeout")
	yield(_wait(0.6), "timeout")


func _charge():
	yield(_telegraph(0.55, "windup"), "completed")
	sprite.play("idle")
	sprite.speed_scale = 3
	_charging = true
	AudioManager.play_sfx("dash", 0, -2)
	var target_x = arena_right - 32 if facing > 0 else arena_left + 32
	var spd = 230 if phase == 1 else 290
	var guard = 0.0
	while abs(global_position.x - target_x) > 8 and guard < 3.0:
		velocity.x = sign(target_x - global_position.x) * spd
		guard += get_physics_process_delta_time()
		yield(get_tree(), "physics_frame")
	velocity.x = 0
	_charging = false
	sprite.speed_scale = 1
	get_tree().call_group("camera", "shake", 6.0, 0.3)
	AudioManager.play_sfx("boss_slam", 0.1)
	yield(_wait(0.5), "timeout")


func _summon():
	if minion_scene == null or get_tree().get_nodes_in_group("minion").size() >= 3:
		yield(_volley(), "completed")
		return
	yield(_telegraph(0.5), "completed")
	for d in [-1, 1]:
		var m = minion_scene.instance()
		m.global_position = global_position + Vector2(d * 60, -70)
		m.add_to_group("minion")
		get_parent().call_deferred("add_child", m)
	yield(_wait(0.6), "timeout")


# ------------------------------------------------------------------ damage
func take_hit(dmg, from, kind):
	if dead or not active or _invuln > 0:
		return false
	_invuln = 0.12
	hp -= dmg
	_flash(Color(1, 1, 1), 0.2)
	emit_signal("health_changed", max(hp, 0), max_hp)
	if hp <= 0:
		_die()
		return true
	var new_phase = phase
	if final_boss:
		if hp <= max_hp * 0.33:
			new_phase = 3
		elif hp <= max_hp * 0.66:
			new_phase = 2
	elif hp <= max_hp * 0.5:
		new_phase = 2
	if new_phase != phase:
		phase = new_phase
		emit_signal("phase_changed", phase)
		AudioManager.play_sfx("boss_roar")
		get_tree().call_group("camera", "shake", 6.0, 0.6)
		SceneManager.flash(Color(1, 0.4, 0.2, 0.35), 0.4)
	return true


func _flash(col, t):
	sprite.material.set_shader_param("flash_color", col)
	var tw = create_tween()
	tw.tween_method(self, "_set_flash", 1.0, 0.0, t)


func _set_flash(v):
	sprite.material.set_shader_param("flash", v)


func _die():
	dead = true
	active = false
	velocity = Vector2.ZERO
	hitbox.set_deferred("monitoring", false)
	for m in get_tree().get_nodes_in_group("minion"):
		if m.has_method("die") and not m.dead:
			m.die()
	sprite.play("windup")
	SceneManager.slowmo(0.3, 1.2)
	AudioManager.stop_music(0.5)
	AudioManager.play_sfx("boss_die")
	get_tree().call_group("camera", "shake", 8.0, 1.6)
	for i in range(8):
		_flash(Color(1, 1, 1) if i % 2 == 0 else Color(1, 0.5, 0.2), 0.12)
		_explode(Vector2(rand_range(-30, 30), rand_range(-70, -10)))
		yield(get_tree().create_timer(0.14, false), "timeout")
	SceneManager.flash(Color(1, 1, 1, 0.9), 0.6)
	var tw = create_tween()
	tw.tween_property(sprite, "modulate:a", 0.0, 0.6)
	yield(tw, "finished")
	emit_signal("defeated")


func _explode(off):
	var p = CPUParticles2D.new()
	p.one_shot = true
	p.amount = 24
	p.lifetime = 0.7
	p.explosiveness = 1.0
	p.spread = 180
	p.initial_velocity = 140
	p.initial_velocity_random = 0.5
	p.gravity = Vector2(0, 200)
	p.scale_amount = 3.0
	p.color = Color(1, 0.7, 0.3)
	p.position = off
	add_child(p)
	p.emitting = true
