extends Area2D
# Enemy / boss projectile. Optional gravity (arcing throws) and wind push.

var velocity = Vector2.ZERO
var grav = 0.0
var frames: SpriteFrames
var push = false
var life = 5.0
var ground_wave = false
var damage = 1


func _ready():
	add_to_group("enemy_projectile")
	if frames:
		$Sprite.frames = frames
	$Sprite.play("default")
	connect("body_entered", self, "_on_body")


func _physics_process(delta):
	velocity.y += grav * delta
	position += velocity * delta
	if not ground_wave:
		rotation = velocity.angle() if grav == 0 else rotation + delta * 8
	life -= delta
	if life <= 0:
		queue_free()


func _on_body(b):
	if b.is_in_group("player"):
		b.take_damage(damage, global_position - velocity.normalized() * 10)
		if push and b.state != "dead":
			b.velocity += Vector2(sign(velocity.x) * 260, -120)
		_pop()
	elif not ground_wave:
		_pop()


func _pop():
	set_deferred("monitoring", false)
	var tw = create_tween()
	tw.tween_property(self, "scale", Vector2(1.8, 1.8), 0.08)
	tw.parallel().tween_property(self, "modulate:a", 0.0, 0.08)
	tw.tween_callback(self, "queue_free")
