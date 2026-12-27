extends Area2D
# Forge brazier checkpoint: saves respawn position and refills hearts.

var lit = false


func _ready():
	connect("body_entered", self, "_on_body")
	if GameState.checkpoint_pos != null and GameState.checkpoint_pos.distance_to(global_position) < 4:
		lit = true
	$Sprite.play("lit" if lit else "unlit")
	$Light.visible = lit


func _on_body(b):
	if not b.is_in_group("player"):
		return
	if GameState.hearts < GameState.MAX_HEARTS:
		GameState.heal(GameState.MAX_HEARTS)
	if lit:
		return
	lit = true
	GameState.checkpoint_pos = global_position
	$Sprite.play("lit")
	$Light.visible = true
	AudioManager.play_sfx("checkpoint")
	var hud = get_tree().get_nodes_in_group("hud")
	if hud.size():
		hud[0].show_message("CHECKPOINT - THE FORGE FLAME REMEMBERS YOU")
