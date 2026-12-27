extends Area2D
# A fragment of the forge-heart, dropped by a defeated Warden.

signal collected

export var shard_id = "ember"
var _taken = false
var _t = 0.0
var _floor_y = 0.0


func _ready():
	connect("body_entered", self, "_on_body")
	$Sprite.frames = load("res://Resources/SpriteFrames/shard_%s.tres" % shard_id)
	$Sprite.play("default")
	$Glow.color = GameState.LEVELS[0]["color"]
	for l in GameState.LEVELS:
		if l["id"] == shard_id:
			$Glow.color = l["color"]
	_floor_y = position.y
	position.y -= 60
	var tw = create_tween()
	tw.tween_property(self, "position:y", _floor_y, 1.0).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)


func _process(delta):
	_t += delta
	$Sprite.position.y = sin(_t * 2.5) * 3.0
	$Glow.scale = Vector2.ONE * (1.0 + sin(_t * 4.0) * 0.15)


func _on_body(b):
	if _taken or not b.is_in_group("player"):
		return
	_taken = true
	emit_signal("collected")
	var tw = create_tween().set_parallel(true)
	tw.tween_property(self, "position:y", position.y - 30, 0.6)
	tw.tween_property(self, "scale", Vector2(2.5, 2.5), 0.6)
	tw.tween_property(self, "modulate:a", 0.0, 0.6)
	tw.chain().tween_callback(self, "queue_free")
