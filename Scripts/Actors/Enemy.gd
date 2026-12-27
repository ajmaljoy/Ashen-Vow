extends KinematicBody2D
class_name Enemy
# ---------------------------------------------------------------------------
# Base class for every corrupted soldier and beast.
# Handles health, hit-flash, knockback, contact damage and death feedback.
# ---------------------------------------------------------------------------

signal killed

export var max_hp = 2
export var contact_damage = 1
export var gravity = 900.0
export var drop_heart_chance = 0.12
export var death_color = Color("ff8a3a")

var hp = 2
var velocity = Vector2.ZERO
var facing = -1
var dead = false
var stun = 0.0
var _contact_t = 0.0
var player = null

onready var sprite = $Sprite
onready var hitbox = $Hitbox


func _ready():
	hp = max_hp
	add_to_group("enemy")
	if sprite.material:
		sprite.material = sprite.material.duplicate()


func _physics_process(delta):
	if dead:
		return
	if player == null or not is_instance_valid(player):
		var ps = get_tree().get_nodes_in_group("player")
		if ps.size() > 0:
			player = ps[0]
	stun -= delta
	_contact_t -= delta
	if _contact_t <= 0:
		for b in hitbox.get_overlapping_bodies():
			if b.is_in_group("player"):
				b.take_damage(contact_damage, global_position)
				_contact_t = 0.4
	if stun > 0:
		velocity.x = move_toward(velocity.x, 0, 500 * delta)
		velocity.y = min(velocity.y + gravity * delta, 400)
		velocity = move_and_slide(velocity, Vector2.UP)
		return
	ai(delta)
	sprite.flip_h = facing < 0


func ai(_delta):
	pass


func player_dist():
	if player == null:
		return Vector2(99999, 99999)
	return player.global_position - global_position


func blocks_hit(_from, _kind):
	return false


func take_hit(dmg, from, kind):
	if dead:
		return false
	if blocks_hit(from, kind):
		AudioManager.play_sfx("shield_block", 0.1)
		velocity.x = sign(global_position.x - from.x) * 90
		stun = 0.15
		_flash(Color(0.6, 0.8, 1.0))
		return false
	hp -= dmg
	_flash(Color(1, 1, 1))
	velocity.x = sign(global_position.x - from.x) * (140 if kind != "smash" else 260)
	velocity.y = -80
	stun = 0.25
	if hp <= 0:
		die()
	return true


func _flash(col):
	if sprite.material:
		sprite.material.set_shader_param("flash_color", col)
		sprite.material.set_shader_param("flash", 1.0)
		var tw = create_tween()
		tw.tween_method(self, "_set_flash", 1.0, 0.0, 0.18)


func _set_flash(v):
	if sprite.material:
		sprite.material.set_shader_param("flash", v)


func die():
	dead = true
	GameState.add_kill()
	AudioManager.play_sfx("enemy_die", 0.15)
	emit_signal("killed")
	$CollisionShape2D.set_deferred("disabled", true)
	hitbox.set_deferred("monitoring", false)
	_burst()
	if randf() < drop_heart_chance and GameState.hearts < GameState.MAX_HEARTS:
		var h = preload("res://Scenes/Objects/HeartPickup.tscn").instance()
		h.global_position = global_position + Vector2(0, -12)
		h.dropped = true
		get_parent().call_deferred("add_child", h)
	var tw = create_tween()
	tw.tween_property(sprite, "modulate:a", 0.0, 0.25)
	tw.tween_callback(self, "queue_free")


func _burst():
	var p = CPUParticles2D.new()
	p.one_shot = true
	p.amount = 18
	p.lifetime = 0.6
	p.explosiveness = 1.0
	p.spread = 180
	p.initial_velocity = 110
	p.initial_velocity_random = 0.6
	p.gravity = Vector2(0, 260)
	p.scale_amount = 2.0
	p.color = death_color
	p.global_position = global_position + Vector2(0, -12)
	get_parent().add_child(p)
	p.emitting = true
	var t = get_tree().create_timer(1.0)
	t.connect("timeout", p, "queue_free")


func edge_ahead():
	# True when there is no ground just ahead (so walkers turn around at ledges).
	var space = get_world_2d().direct_space_state
	var from = global_position + Vector2(facing * 10, -4)
	var hit = space.intersect_ray(from, from + Vector2(0, 14), [self], 1)
	return hit.empty()
