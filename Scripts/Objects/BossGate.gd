extends StaticBody2D
# Portcullis that slams shut behind Kael when the boss fight starts.

var closed = false
onready var start_y = position.y


func _ready():
	$CollisionShape2D.set_deferred("disabled", true)
	position.y = start_y - 64


func close():
	if closed:
		return
	closed = true
	$CollisionShape2D.set_deferred("disabled", false)
	var tw = create_tween()
	tw.tween_property(self, "position:y", start_y, 0.35).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_callback(self, "_thud")


func open():
	closed = false
	$CollisionShape2D.set_deferred("disabled", true)
	create_tween().tween_property(self, "position:y", start_y - 64, 1.0)


func _thud():
	AudioManager.play_sfx("boss_slam", 0.0, -4)
	get_tree().call_group("camera", "shake", 5.0, 0.3)
