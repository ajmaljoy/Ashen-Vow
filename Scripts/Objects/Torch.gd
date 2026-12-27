extends Node2D
# Flickering wall torch with a soft glow.
var _t = 0.0


func _ready():
	_t = randf() * 10.0
	$Sprite.play("default")
	$Sprite.frame = randi() % 3


func _process(delta):
	_t += delta
	$Glow.modulate.a = 0.35 + sin(_t * 9.0) * 0.06 + sin(_t * 23.0) * 0.04
