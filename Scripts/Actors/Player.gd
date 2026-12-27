extends KinematicBody2D
# ---------------------------------------------------------------------------
# Kael - the player character.
# Movement is tuned for responsive platforming (coyote time, jump buffering,
# variable jump height) so failure feels fair - supporting cognitive flow.
# Abilities are unlocked one per Warden and gated through GameState.
# ---------------------------------------------------------------------------

signal died

const FIRE_SCENE = preload("res://Scenes/Actors/PlayerFire.tscn")
const GHOST_TEX = preload("res://Assets/Sprites/Player/kael_dash.png")

export var run_speed = 125.0
export var accel = 1000.0
export var friction = 1300.0
export var air_accel = 750.0
export var gravity = 900.0
export var max_fall = 330.0
export var jump_velocity = -310.0
export var double_jump_velocity = -255.0
export var dash_speed = 330.0
export var dash_time = 0.17
export var climb_speed = 75.0
export var swim_speed = 85.0

var velocity = Vector2.ZERO
var facing = 1
var state = "normal"            # normal, dash, climb, swim, smash, hurt, dead
var control_locked = false
var in_boss = false
var fall_limit = 100000.0

var _coyote = 0.0
var _jump_buffer = 0.0
var _can_double = true
var _can_air_dash = true
var _jump_cut = false
var _dash_t = 0.0
var _dash_cd = 0.0
var _attack_t = 0.0
var _attack_cd = 0.0
var _fire_cd = 0.0
var _smash_t = 0.0
var _smash_cd = 0.0
var _hurt_t = 0.0
var _invuln = 0.0
var _swim_stroke = 0.0
var _ghost_t = 0.0
var _safe_t = 0.0
var _was_on_floor = true
var _last_fall_speed = 0.0
var _hit_list = []
var water_count = 0
var vine_count = 0
var updraft_count = 0
var last_safe_pos = Vector2.ZERO
var gliding = false

onready var sprite = $Sprite
onready var attack_area = $AttackArea
onready var smash_area = $SmashArea
onready var dust = $Dust


func _ready():
	add_to_group("player")
	last_safe_pos = global_position
	sprite.play("idle")


func _physics_process(delta):
	_tick_timers(delta)
	if state == "dead":
		velocity.y = min(velocity.y + gravity * delta, max_fall)
		velocity.x = move_toward(velocity.x, 0, friction * delta)
		velocity = move_and_slide(velocity, Vector2.UP)
		return

	var dir = 0.0
	if not control_locked:
		dir = Input.get_action_strength("move_right") - Input.get_action_strength("move_left")
		if abs(dir) < 0.3:
			dir = 0.0
		else:
			dir = sign(dir)
		if Input.is_action_just_pressed("jump"):
			_jump_buffer = 0.12
	if dir != 0 and state in ["normal", "swim", "climb"]:
		facing = int(dir)

	_update_state_transitions()

	match state:
		"normal":
			_state_normal(delta, dir)
		"dash":
			_state_dash(delta)
		"climb":
			_state_climb(delta, dir)
		"swim":
			_state_swim(delta, dir)
		"smash":
			_state_smash(delta)
		"hurt":
			velocity.y = min(velocity.y + gravity * delta, max_fall)
			velocity.x = move_toward(velocity.x, 0, 400 * delta)
			if _hurt_t <= 0:
				state = "normal"

	if not control_locked and state in ["normal", "swim"]:
		_handle_actions()

	_last_fall_speed = velocity.y
	velocity = move_and_slide(velocity, Vector2.UP, true, 4, 0.9, false)

	var on_floor = is_on_floor()
	if on_floor:
		_coyote = 0.1
		_can_double = true
		_can_air_dash = true
		if not _was_on_floor and _last_fall_speed > 200:
			_spawn_dust()
			AudioManager.play_sfx("land", 0.1, -6)
		_safe_t -= delta
		if _safe_t <= 0 and state == "normal":
			_safe_t = 0.25
			_record_safe_position()
	_was_on_floor = on_floor

	_update_attack_hits()
	_update_animation(dir)

	if global_position.y > fall_limit:
		hazard_hit()


func _tick_timers(delta):
	_coyote -= delta
	_jump_buffer -= delta
	_dash_cd -= delta
	_attack_t -= delta
	_attack_cd -= delta
	_fire_cd -= delta
	_smash_cd -= delta
	_hurt_t -= delta
	_swim_stroke -= delta
	if _invuln > 0:
		_invuln -= delta
		sprite.visible = int(_invuln * 20) % 2 == 0 or _invuln <= 0
	else:
		sprite.visible = true


func _update_state_transitions():
	if state in ["dash", "smash", "hurt", "dead"]:
		return
	if water_count > 0:
		if state != "swim":
			state = "swim"
			gliding = false
			velocity.y *= 0.3
			AudioManager.play_sfx("splash", 0.1)
		return
	elif state == "swim":
		state = "normal"
		if Input.is_action_pressed("jump") or Input.is_action_pressed("move_up"):
			velocity.y = jump_velocity * 0.9  # leap out of the water
	if vine_count > 0 and GameState.has_ability("climb") and not control_locked:
		if state == "normal" and (Input.is_action_pressed("move_up") or (Input.is_action_pressed("move_down") and not is_on_floor())):
			state = "climb"
			velocity = Vector2.ZERO
			gliding = false
	elif state == "climb":
		state = "normal"


# ------------------------------------------------------------------ states
func _state_normal(delta, dir):
	var target = dir * run_speed
	var a = accel if is_on_floor() else air_accel
	if dir == 0:
		a = friction if is_on_floor() else air_accel * 0.6
	velocity.x = move_toward(velocity.x, target, a * delta)

	# Jump / coyote / buffer / double jump
	if _jump_buffer > 0 and not control_locked:
		if _coyote > 0:
			_do_jump(jump_velocity)
		elif _can_double:
			_can_double = false
			_do_jump(double_jump_velocity, true)
	if not Input.is_action_pressed("jump") and velocity.y < -120 and not _jump_cut:
		velocity.y *= 0.5
		_jump_cut = true

	# Gravity + Wind Gust glide
	var g = gravity
	gliding = false
	if GameState.has_ability("windgust") and not is_on_floor() and Input.is_action_pressed("jump") and not control_locked:
		if velocity.y > 0 or updraft_count > 0:
			gliding = true
	if updraft_count > 0:
		if gliding:
			velocity.y = max(velocity.y - 1500 * delta, -170)
			g = 0
		else:
			g = gravity * 0.55
	velocity.y = min(velocity.y + g * delta, max_fall)
	if gliding and updraft_count == 0:
		velocity.y = min(velocity.y, 42)


func _state_dash(delta):
	_dash_t -= delta
	velocity = Vector2(facing * dash_speed, 0)
	_ghost_t -= delta
	if _ghost_t <= 0:
		_ghost_t = 0.03
		_spawn_ghost()
	if _dash_t <= 0 or is_on_wall():
		state = "normal"
		velocity.x = facing * run_speed


func _state_climb(delta, dir):
	var v = Input.get_action_strength("move_down") - Input.get_action_strength("move_up")
	if control_locked:
		v = 0
	velocity.y = v * climb_speed
	velocity.x = dir * 40
	if _jump_buffer > 0:
		state = "normal"
		_do_jump(jump_velocity * 0.9)
		velocity.x = facing * run_speed


func _state_swim(delta, dir):
	velocity.x = move_toward(velocity.x, dir * swim_speed, 500 * delta)
	velocity.y = min(velocity.y + 220 * delta, 70)
	if Input.is_action_pressed("move_down"):
		velocity.y = min(velocity.y + 300 * delta, 110)
	if not control_locked and (_jump_buffer > 0 or (Input.is_action_pressed("move_up") and _swim_stroke <= 0)):
		if _swim_stroke <= 0:
			_swim_stroke = 0.28
			_jump_buffer = 0
			velocity.y = -135
			AudioManager.play_sfx("splash", 0.3, -14)


func _state_smash(delta):
	_smash_t -= delta
	velocity.x = move_toward(velocity.x, 0, 1200 * delta)
	velocity.y = min(velocity.y + gravity * delta, max_fall)
	if _smash_t <= 0.22 and _smash_t + delta > 0.22:
		# impact frame
		get_tree().call_group("camera", "shake", 4.0, 0.25)
		AudioManager.play_sfx("boss_slam", 0.1, -6)
		_spawn_dust()
		for b in smash_area.get_overlapping_bodies():
			if b.has_method("take_hit"):
				b.take_hit(3, global_position, "smash")
			elif b.has_method("smash"):
				b.smash()
	if _smash_t <= 0:
		state = "normal"


# ------------------------------------------------------------------ actions
func _handle_actions():
	if Input.is_action_just_pressed("dash") and GameState.has_ability("dash") and _dash_cd <= 0 and state == "normal":
		if is_on_floor() or _can_air_dash:
			if not is_on_floor():
				_can_air_dash = false
			state = "dash"
			_dash_t = dash_time
			_dash_cd = 0.5
			_invuln = max(_invuln, dash_time + 0.05)
			AudioManager.play_sfx("dash", 0.05)
			return
	if Input.is_action_just_pressed("attack") and _attack_cd <= 0:
		_attack_t = 0.24
		_attack_cd = 0.3
		_hit_list.clear()
		sprite.play("attack")
		sprite.frame = 0
		AudioManager.play_sfx("swing", 0.15)
		_spawn_slash()
	if Input.is_action_just_pressed("fire_strike") and GameState.has_ability("firestrike") and _fire_cd <= 0:
		_fire_cd = 0.65
		_attack_t = 0.2
		sprite.play("attack")
		sprite.frame = 1
		var f = FIRE_SCENE.instance()
		f.global_position = global_position + Vector2(facing * 14, -14)
		f.direction = facing
		get_parent().add_child(f)
		AudioManager.play_sfx("fire_strike", 0.1)
	if Input.is_action_just_pressed("shield_break") and GameState.has_ability("shieldbreak") and _smash_cd <= 0 and state == "normal":
		state = "smash"
		_smash_t = 0.42
		_smash_cd = 0.75
		sprite.play("smash")
		sprite.frame = 0


func _do_jump(v, double = false):
	velocity.y = v
	_coyote = 0
	_jump_buffer = 0
	_jump_cut = false
	if double:
		AudioManager.play_sfx("double_jump", 0.05)
		_spawn_dust()
	else:
		AudioManager.play_sfx("jump", 0.08)


func _update_attack_hits():
	if _attack_t <= 0 or _attack_t > 0.2:
		return
	attack_area.scale.x = facing
	for b in attack_area.get_overlapping_bodies():
		if b in _hit_list:
			continue
		if b.has_method("take_hit"):
			_hit_list.append(b)
			if b.take_hit(1, global_position, "hammer"):
				SceneManager.hitstop(55)
				get_tree().call_group("camera", "shake", 2.0, 0.12)
				AudioManager.play_sfx("hit", 0.15)


# ------------------------------------------------------------------ damage
func take_damage(amount, source_pos, knock = true):
	if _invuln > 0 or state in ["dead", "dash"] or control_locked:
		return
	GameState.damage(amount, in_boss)
	AudioManager.play_sfx("hurt", 0.05)
	get_tree().call_group("camera", "shake", 5.0, 0.3)
	SceneManager.hitstop(90)
	if GameState.hearts <= 0:
		die()
		return
	_invuln = 1.3
	if knock:
		state = "hurt"
		_hurt_t = 0.28
		var dx = sign(global_position.x - source_pos.x)
		if dx == 0:
			dx = -facing
		velocity = Vector2(dx * 170, -190)


func hazard_hit():
	# Spikes, lava and falling: lose a heart and return to the last safe ledge.
	if state == "dead":
		return
	var was = _invuln
	_invuln = 0
	if control_locked:
		global_position = last_safe_pos
		return
	take_damage(1, global_position, false)
	if state != "dead":
		_invuln = max(1.3, was)
		global_position = last_safe_pos
		velocity = Vector2.ZERO
		state = "normal"
		SceneManager.flash(Color(0, 0, 0, 0.7), 0.4)


func die():
	state = "dead"
	GameState.register_death()
	sprite.play("hurt")
	velocity = Vector2(-facing * 120, -220)
	SceneManager.slowmo(0.35, 0.8)
	AudioManager.stop_music(0.8)
	AudioManager.play_sfx("game_over")
	emit_signal("died")
	yield(get_tree().create_timer(1.4, false), "timeout")
	SceneManager.change_scene("res://Scenes/UI/GameOverScene.tscn", 0.6)


func heal_full():
	GameState.set_hearts(GameState.MAX_HEARTS)


func _record_safe_position():
	# Only record when standing on solid ground away from ledges.
	var space = get_world_2d().direct_space_state
	var ok = true
	for ox in [-6, 6]:
		var from = global_position + Vector2(ox, -2)
		var hit = space.intersect_ray(from, from + Vector2(0, 8), [self], 1)
		if hit.empty():
			ok = false
	if ok:
		last_safe_pos = global_position


# ------------------------------------------------------------------ visuals
func _update_animation(dir):
	sprite.flip_h = facing < 0
	attack_area.scale.x = facing
	smash_area.scale.x = facing
	if state == "dead":
		return
	if state == "smash":
		return
	if _attack_t > 0:
		if sprite.animation != "attack":
			sprite.play("attack")
		return
	var anim = "idle"
	match state:
		"dash":
			anim = "dash"
		"hurt":
			anim = "hurt"
		"climb":
			anim = "climb"
			sprite.speed_scale = 1.0 if abs(velocity.y) > 1 else 0.0
		"swim":
			anim = "swim"
		_:
			if not is_on_floor():
				if gliding:
					anim = "glide"
				else:
					anim = "jump" if velocity.y < 0 else "fall"
			elif abs(velocity.x) > 10:
				anim = "run"
	if state != "climb":
		sprite.speed_scale = 1.0
	if sprite.animation != anim:
		sprite.play(anim)


func _spawn_dust():
	dust.restart()
	dust.emitting = true


func _spawn_ghost():
	var s = Sprite.new()
	s.texture = GHOST_TEX
	s.flip_h = facing < 0
	s.global_position = sprite.global_position
	s.modulate = Color(1.0, 0.55, 0.25, 0.6)
	get_parent().add_child(s)
	var tw = s.create_tween()
	tw.tween_property(s, "modulate:a", 0.0, 0.22)
	tw.tween_callback(s, "queue_free")


func _spawn_slash():
	var s = AnimatedSprite.new()
	s.frames = preload("res://Resources/SpriteFrames/slash.tres")
	s.flip_h = facing < 0
	s.position = Vector2(facing * 14, -14)
	add_child(s)
	s.play("default")
	s.connect("animation_finished", s, "queue_free")
