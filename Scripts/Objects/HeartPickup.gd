extends Area2D
# Restores one heart (sustenance reward).

var dropped = false
var _taken = false
var _t = 0.0
onready var base_y = position.y


func _ready():
	if not dropped and GameState.is_collected(str(get_path())):
		queue_free()
		return
	connect("body_entered", self, "_on_body")
	if dropped:
		var tw = create_tween()
		tw.tween_property(self, "position:y", position.y - 10, 0.2).set_ease(Tween.EASE_OUT)
		tw.tween_property(self, "position:y", position.y, 0.3).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)


func _process(delta):
	_t += delta
	$Sprite.scale = Vector2.ONE * (1.0 + sin(_t * 5.0) * 0.08)


func _on_body(b):
	if _taken or not b.is_in_group("player"):
		return
	if GameState.hearts >= GameState.MAX_HEARTS:
		return
	_taken = true
	if not dropped:
		GameState.mark_collected(str(get_path()))
	GameState.heal(1)
	AudioManager.play_sfx("heart")
	var tw = create_tween().set_parallel(true)
	tw.tween_property(self, "scale", Vector2(2, 2), 0.2)
	tw.tween_property(self, "modulate:a", 0.0, 0.2)
	tw.chain().tween_callback(self, "queue_free")
