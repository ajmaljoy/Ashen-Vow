extends Area2D
# Spikes / lava: costs a heart and sends Kael back to the last safe ledge.

func _ready():
	connect("body_entered", self, "_on_body")
	if has_node("Sprite") and $Sprite is AnimatedSprite:
		$Sprite.play("default")


func _on_body(b):
	if b.is_in_group("player"):
		b.hazard_hit()
	elif b.has_method("die") and "dead" in b and not b.dead and b.is_in_group("enemy"):
		b.die()
