extends Area2D
# Starts the boss intro cinematic when Kael crosses into the arena.

signal triggered
var done = false


func _ready():
	connect("body_entered", self, "_on_body")


func _on_body(b):
	if done or not b.is_in_group("player"):
		return
	done = true
	emit_signal("triggered")
