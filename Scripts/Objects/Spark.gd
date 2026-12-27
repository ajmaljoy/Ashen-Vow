extends Area2D
# Forge spark: the core collectible (score + star rating). Gently magnetises
# toward Kael when close so near-misses still feel rewarding.

var _taken = false
var _t = 0.0
var _player = null
onready var base_y = position.y


func _ready():
	if GameState.is_collected(str(get_path())):
		queue_free()
		return
	_t = randf() * 6.0
	$Sprite.play("default")
	connect("body_entered", self, "_on_body")


func _physics_process(delta):
	if _taken:
		return
	_t += delta
	if _player == null:
		var ps = get_tree().get_nodes_in_group("player")
		if ps.size():
			_player = ps[0]
	if _player and global_position.distance_to(_player.global_position + Vector2(0, -12)) < 36:
		global_position = global_position.move_toward(_player.global_position + Vector2(0, -12), 160 * delta)
	else:
		position.y = base_y + sin(_t * 3.0) * 2.0


func _on_body(b):
	if _taken or not b.is_in_group("player"):
		return
	_taken = true
	GameState.add_spark(str(get_path()))
	AudioManager.play_sfx("spark", 0.08, -4)
	var tw = create_tween().set_parallel(true)
	tw.tween_property(self, "position:y", position.y - 14, 0.25)
	tw.tween_property(self, "modulate:a", 0.0, 0.25)
	tw.chain().tween_callback(self, "queue_free")
