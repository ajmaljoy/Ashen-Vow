extends Control
# Shown when Kael's hearts run out. Encourages another attempt (low
# frustration: you return to the last brazier with all pickups kept).

const LINES = [
	"Even tempered steel must return to the fire.",
	"The Wardens learn nothing. You learn everything.",
	"Every fall teaches the hammer where to strike.",
	"The forge-heart still waits for you.",
]


func _ready():
	randomize()
	$Quote.text = LINES[randi() % LINES.size()]
	var d = GameState.level_data()
	$Info.text = "%s  -  Falls this level: %d" % [d["area"], GameState.level_deaths]
	$Buttons/Retry.connect("pressed", self, "_retry")
	$Buttons/Restart.connect("pressed", self, "_restart")
	$Buttons/Menu.connect("pressed", self, "_menu")
	$Buttons/Retry.text = "RISE AGAIN (CHECKPOINT)" if GameState.checkpoint_pos != null else "RISE AGAIN"
	$Buttons/Retry.grab_focus()
	$Title.modulate.a = 0
	var tw = create_tween()
	tw.tween_property($Title, "modulate:a", 1.0, 1.2)


func _retry():
	AudioManager.play_sfx("ui_select")
	SceneManager.reload_level_from_checkpoint()


func _restart():
	AudioManager.play_sfx("ui_select")
	SceneManager.load_level(GameState.current_level)


func _menu():
	AudioManager.play_sfx("ui_back")
	SceneManager.change_scene("res://Scenes/UI/MainMenu.tscn")
