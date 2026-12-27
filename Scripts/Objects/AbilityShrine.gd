extends Area2D
# Shard echo shrine: teaches the level's new ability with a short dialogue
# ("teach before test" - the ability is then used in a safe space first).

export var ability_id = "dash"
export(Array, String) var lines = []
var used = false


func _ready():
	connect("body_entered", self, "_on_body")
	$Sprite.play("default")
	if GameState.has_ability(ability_id) and GameState.checkpoint_pos != null:
		used = true
		$Sprite.modulate = Color(0.5, 0.5, 0.5)


func _on_body(b):
	if used or not b.is_in_group("player"):
		return
	used = true
	var level = get_tree().current_scene
	var dl = []
	for i in range(lines.size()):
		var parts = lines[i].split("|")
		dl.append({"name": parts[0], "text": parts[1]})
	if level.has_method("play_dialogue"):
		yield(level.play_dialogue(dl), "completed")
	GameState.unlock_ability(ability_id)
	var info = GameState.ABILITIES[ability_id]
	SceneManager.show_toast(info["name"] + "  [" + info["key"] + "]", "NEW ABILITY UNLOCKED", "shard")
	$Sprite.modulate = Color(0.5, 0.5, 0.5)
