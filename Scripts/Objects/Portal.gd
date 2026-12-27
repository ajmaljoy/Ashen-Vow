extends Area2D
# Exit portal. Hidden until the Warden falls.

signal entered

var open = false


func _ready():
	visible = false
	monitoring = false
	connect("body_entered", self, "_on_body")
	$Sprite.play("default")


func open_portal():
	open = true
	visible = true
	scale = Vector2(0.1, 0.1)
	set_deferred("monitoring", true)
	AudioManager.play_sfx("portal")
	var tw = create_tween()
	tw.tween_property(self, "scale", Vector2.ONE, 0.8).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func _on_body(b):
	if open and b.is_in_group("player"):
		open = false
		emit_signal("entered")
