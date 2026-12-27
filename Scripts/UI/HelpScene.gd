extends Control
# Help Scene: Controls / How to Play / HUD guide pages.

onready var pages = $Panel/Pages
onready var tabs = $Panel/Tabs
var _page = 0


func _ready():
	for i in range(tabs.get_child_count()):
		tabs.get_child(i).connect("pressed", self, "_show", [i])
	$Back.connect("pressed", self, "_back")
	_show(0)
	$Back.grab_focus()


func _show(i):
	_page = i
	AudioManager.play_sfx("ui_move")
	for k in range(pages.get_child_count()):
		pages.get_child(k).visible = k == i
		tabs.get_child(k).pressed = k == i


func _unhandled_input(event):
	if event.is_action_pressed("pause"):
		_back()
	elif event.is_action_pressed("move_right") or event.is_action_pressed("ui_right"):
		_show((_page + 1) % pages.get_child_count())
	elif event.is_action_pressed("move_left") or event.is_action_pressed("ui_left"):
		_show((_page + pages.get_child_count() - 1) % pages.get_child_count())


func _back():
	AudioManager.play_sfx("ui_back")
	SceneManager.change_scene("res://Scenes/UI/MainMenu.tscn")
