extends Control
# About Scene: team, credits, asset sources, copyright and references.

func _ready():
	$Back.connect("pressed", self, "_back")
	$Back.grab_focus()


func _unhandled_input(event):
	var sb = $Panel/Text.get_v_scroll()
	if event.is_action_pressed("pause"):
		_back()
	elif event.is_action_pressed("move_down") or event.is_action_pressed("ui_down"):
		sb.value += 32
	elif event.is_action_pressed("move_up") or event.is_action_pressed("ui_up"):
		sb.value -= 32


func _back():
	AudioManager.play_sfx("ui_back")
	SceneManager.change_scene("res://Scenes/UI/MainMenu.tscn")
