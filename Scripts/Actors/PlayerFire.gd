extends Area2D
# Fire Strike: Kael's ranged hammer flame. Damages enemies, bosses and
# burns through enemy projectiles.

var direction = 1
var speed = 270.0
var life = 1.1


func _ready():
	$Sprite.flip_h = direction < 0
	$Sprite.play("default")
	connect("body_entered", self, "_on_body")
	connect("area_entered", self, "_on_area")


func _physics_process(delta):
	position.x += direction * speed * delta
	life -= delta
	if life <= 0:
		_pop()


func _on_body(b):
	if b.has_method("take_hit"):
		if b.take_hit(1, global_position - Vector2(direction * 10, 0), "fire"):
			AudioManager.play_sfx("hit", 0.15)
			SceneManager.hitstop(40)
	_pop()


func _on_area(a):
	if a.is_in_group("enemy_projectile"):
		a._pop()


func _pop():
	set_deferred("monitoring", false)
	set_physics_process(false)
	var tw = create_tween()
	tw.tween_property(self, "scale", Vector2(2, 2), 0.1)
	tw.parallel().tween_property(self, "modulate:a", 0.0, 0.1)
	tw.tween_callback(self, "queue_free")
