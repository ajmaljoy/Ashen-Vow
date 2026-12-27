extends Control
# ---------------------------------------------------------------------------
# Main Menu - Play / Story / Help / Rewards / About / Quit.
# Play opens the level select (Continue + unlocked levels with best stars).
# Full keyboard, mouse and gamepad navigation.
# ---------------------------------------------------------------------------

onready var buttons = $Menu
onready var level_select = $LevelSelect
var _t = 0.0


func _ready():
	get_tree().paused = false
	AudioManager.play_music("menu")
	level_select.visible = false
	for b in buttons.get_children():
		b.connect("focus_entered", self, "_on_focus", [b])
		b.connect("mouse_entered", b, "grab_focus")
	$Menu/Play.connect("pressed", self, "_play")
	$Menu/Story.connect("pressed", self, "_story")
	$Menu/Help.connect("pressed", self, "_go", ["res://Scenes/UI/HelpScene.tscn"])
	$Menu/Rewards.connect("pressed", self, "_go", ["res://Scenes/UI/RewardsScene.tscn"])
	$Menu/About.connect("pressed", self, "_go", ["res://Scenes/UI/AboutScene.tscn"])
	$Menu/Quit.connect("pressed", self, "_quit")
	$LevelSelect/Panel/Back.connect("pressed", self, "_close_select")
	$LevelSelect/Panel/NewGame.connect("pressed", self, "_new_game")
	var grid = $LevelSelect/Panel/Grid
	for i in range(grid.get_child_count()):
		grid.get_child(i).connect("pressed", self, "_start_level", [i])
	$Footer.text = "Stars %d/18   Fragments %d/6   Achievements %d/%d" % [GameState.total_stars(), GameState.shards.size(), GameState.achievements.size(), GameState.ACHIEVEMENTS.size()]
	$Menu/Play.grab_focus()
	# intro animation: menu slides in
	$Menu.rect_position.x += 60
	$Menu.modulate.a = 0
	var tw = create_tween().set_parallel(true)
	tw.tween_property($Menu, "rect_position:x", $Menu.rect_position.x - 60, 0.6).set_trans(Tween.TRANS_QUART).set_ease(Tween.EASE_OUT)
	tw.tween_property($Menu, "modulate:a", 1.0, 0.6)


func _process(delta):
	_t += delta
	$Scene/Banner.rotation = sin(_t * 1.3) * 0.04
	$Scene/Kael.position.y = 268 + (1 if int(_t * 2) % 2 == 0 else 0)


func _on_focus(b):
	AudioManager.play_sfx("ui_move")


func _play():
	AudioManager.play_sfx("ui_select")
	if not GameState.has_progress():
		_new_game()
		return
	_open_select()


func _open_select():
	level_select.visible = true
	var grid = $LevelSelect/Panel/Grid
	for i in range(grid.get_child_count()):
		var b = grid.get_child(i)
		var d = GameState.LEVELS[i]
		var unlocked = i <= GameState.unlocked_level
		b.disabled = not unlocked
		b.get_node("Name").text = ("%d. %s" % [i + 1, d["title"]]) if unlocked else "%d. ???" % (i + 1)
		b.get_node("Area").text = d["area"] if unlocked else "Locked"
		b.get_node("Swatch").color = d["color"] if unlocked else Color(0.2, 0.18, 0.22)
		for s in range(3):
			b.get_node("Stars").get_child(s).texture = load("res://Assets/Sprites/UI/star_full.png") if s < GameState.best_stars[i] else load("res://Assets/Sprites/UI/star_empty.png")
	var first = grid.get_child(min(GameState.unlocked_level, 5))
	first.grab_focus()


func _close_select():
	AudioManager.play_sfx("ui_back")
	level_select.visible = false
	$Menu/Play.grab_focus()


func _new_game():
	AudioManager.play_sfx("ui_select")
	GameState.new_game()
	if not GameState.intro_seen:
		GameState.intro_next = "level"
		SceneManager.change_scene("res://Scenes/UI/IntroScene.tscn")
	else:
		SceneManager.load_level(0)


func _start_level(i):
	AudioManager.play_sfx("ui_select")
	SceneManager.load_level(i)


func _story():
	AudioManager.play_sfx("ui_select")
	GameState.intro_next = "menu"
	SceneManager.change_scene("res://Scenes/UI/IntroScene.tscn")


func _go(path):
	AudioManager.play_sfx("ui_select")
	SceneManager.change_scene(path)


func _quit():
	GameState.save_game()
	get_tree().quit()


func _unhandled_input(event):
	if event.is_action_pressed("pause") and level_select.visible:
		_close_select()
