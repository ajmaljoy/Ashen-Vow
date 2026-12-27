extends Area2D
# Tutorial / lore signboard: fades a hint panel in when Kael walks past.

export(String, MULTILINE) var message = "Hello"
var _tw


func _ready():
	$Hint/Label.text = message
	$Hint.modulate.a = 0.0
	connect("body_entered", self, "_on_enter")
	connect("body_exited", self, "_on_exit")
	yield(get_tree(), "idle_frame")
	# keep the hint panel on-screen width and centred over the sign
	$Hint.rect_position.x = -$Hint.rect_size.x / 2


func _fade(a):
	if _tw:
		_tw.kill()
	_tw = create_tween()
	_tw.tween_property($Hint, "modulate:a", a, 0.2)


func _on_enter(b):
	if b.is_in_group("player"):
		GameState.read_sign(str(get_path()))
		_fade(1.0)


func _on_exit(b):
	if b.is_in_group("player"):
		_fade(0.0)
