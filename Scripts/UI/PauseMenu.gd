extends CanvasLayer
# ---------------------------------------------------------------------------
# Pause menu (Esc) and Inventory / Progress screen (Tab or I).
# Inventory tabs: Map | Fragments | Abilities | Settings (Part One design).
# ---------------------------------------------------------------------------

const TABS = ["Map", "Fragments", "Abilities", "Settings"]

onready var root = $Root
onready var pause_panel = $Root/PausePanel
onready var inventory = $Root/Inventory
onready var help_panel = $Root/HelpPanel
onready var pages = $Root/Inventory/Pages
onready var tabbar = $Root/Inventory/Tabs

var _tab = 1


func _ready():
	pause_mode = Node.PAUSE_MODE_PROCESS
	root.visible = false
	for i in range(TABS.size()):
		var b = tabbar.get_child(i)
		b.connect("pressed", self, "_select_tab", [i])
	$Root/PausePanel/VBox/Resume.connect("pressed", self, "close")
	$Root/PausePanel/VBox/Inventory.connect("pressed", self, "open_inventory")
	$Root/PausePanel/VBox/Restart.connect("pressed", self, "_restart")
	$Root/PausePanel/VBox/Help.connect("pressed", self, "_help")
	$Root/PausePanel/VBox/Menu.connect("pressed", self, "_menu")
	$Root/HelpPanel/Back.connect("pressed", self, "_back_to_pause")
	var s = pages.get_node("Settings")
	s.get_node("Music").value = GameState.settings["music"] * 100
	s.get_node("SFX").value = GameState.settings["sfx"] * 100
	s.get_node("Fullscreen").pressed = GameState.settings["fullscreen"]
	s.get_node("Music").connect("value_changed", self, "_on_music")
	s.get_node("SFX").connect("value_changed", self, "_on_sfx")
	s.get_node("Fullscreen").connect("toggled", self, "_on_fullscreen")


func _unhandled_input(event):
	var lvl = get_tree().current_scene
	var dlg = lvl.get_node_or_null("DialogueBox")
	if dlg and dlg.active:
		return
	if lvl.has_node("Player") and lvl.get_node("Player").state == "dead":
		return
	if event.is_action_pressed("pause"):
		if root.visible:
			if inventory.visible or help_panel.visible:
				_back_to_pause()
			else:
				close()
		else:
			open_pause()
		get_tree().set_input_as_handled()
	elif event.is_action_pressed("inventory"):
		if root.visible and inventory.visible:
			close()
		else:
			open_inventory()
		get_tree().set_input_as_handled()
	elif root.visible and inventory.visible:
		if event.is_action_pressed("ui_right") or event.is_action_pressed("move_right"):
			_select_tab((_tab + 1) % TABS.size())
		elif event.is_action_pressed("ui_left") or event.is_action_pressed("move_left"):
			_select_tab((_tab + TABS.size() - 1) % TABS.size())


func open_pause():
	if get_tree().current_scene.get_node("LevelComplete").root_visible():
		return
	get_tree().paused = true
	root.visible = true
	pause_panel.visible = true
	inventory.visible = false
	help_panel.visible = false
	AudioManager.duck_music(-12)
	AudioManager.play_sfx("ui_select")
	$Root/PausePanel/VBox/Resume.grab_focus()


func open_inventory():
	get_tree().paused = true
	root.visible = true
	pause_panel.visible = false
	help_panel.visible = false
	inventory.visible = true
	_build_pages()
	_select_tab(_tab)
	AudioManager.duck_music(-12)
	AudioManager.play_sfx("ui_select")


func close():
	root.visible = false
	get_tree().paused = false
	AudioManager.unduck_music()
	AudioManager.play_sfx("ui_back")
	GameState.save_game()


func _back_to_pause():
	inventory.visible = false
	help_panel.visible = false
	pause_panel.visible = true
	AudioManager.play_sfx("ui_back")
	$Root/PausePanel/VBox/Resume.grab_focus()


func _help():
	pause_panel.visible = false
	help_panel.visible = true
	$Root/HelpPanel/Back.grab_focus()


func _restart():
	get_tree().paused = false
	AudioManager.unduck_music()
	SceneManager.reload_level_from_checkpoint()


func _menu():
	get_tree().paused = false
	GameState.timer_running = false
	GameState.save_game()
	AudioManager.unduck_music()
	SceneManager.change_scene("res://Scenes/UI/MainMenu.tscn")


func _select_tab(i):
	_tab = i
	AudioManager.play_sfx("ui_move")
	for k in range(TABS.size()):
		var b = tabbar.get_child(k)
		b.pressed = k == i
		pages.get_child(k).visible = k == i


# ------------------------------------------------------------------ pages
func _build_pages():
	# Fragments page
	var fr = pages.get_node("Fragments")
	fr.get_node("Left/Title").text = "Fragments (%d/6)" % GameState.shards.size()
	var slots = fr.get_node("Left/Slots")
	for i in range(6):
		var slot = slots.get_child(i)
		var id = GameState.LEVELS[i]["id"]
		var a = AtlasTexture.new()
		a.atlas = load("res://Assets/Sprites/Props/shard_%s.png" % id)
		a.region = Rect2(0, 0, 16, 16)
		slot.get_node("Icon").texture = a
		slot.get_node("Icon").modulate = Color(1, 1, 1, 1) if id in GameState.shards else Color(0.15, 0.15, 0.2, 0.8)
	var cur = GameState.current_ability_id()
	var right = fr.get_node("Right")
	if cur == "all":
		right.get_node("Icon").texture = load("res://Assets/Sprites/UI/icon_all.png")
		right.get_node("Name").text = "All Abilities"
		right.get_node("Desc").text = "Every power reclaimed from the Wardens now answers your call."
	else:
		if not GameState.has_ability(cur):
			cur = "hammer"
		right.get_node("Icon").texture = load("res://Assets/Sprites/UI/icon_%s.png" % cur)
		right.get_node("Name").text = GameState.ABILITIES[cur]["name"]
		right.get_node("Desc").text = GameState.ABILITIES[cur]["desc"]
	var lvl = GameState.level_data()
	fr.get_node("Left/Hint").text = "Next: defeat the %s" % lvl["title"] if not lvl["id"] in GameState.shards else "This region's fragment is reclaimed."
	# Map page
	var mp = pages.get_node("Map/List")
	for i in range(6):
		var row = mp.get_child(i)
		var d = GameState.LEVELS[i]
		var status = ""
		if i == GameState.current_level:
			status = "  < YOU ARE HERE"
		elif d["id"] in GameState.shards:
			status = "  RECLAIMED"
		elif i > GameState.unlocked_level:
			status = "  ???"
		row.get_node("Name").text = "%d. %s - %s%s" % [i + 1, d["area"], d["title"], status]
		row.get_node("Name").modulate = d["color"].lightened(0.3) if i <= max(GameState.unlocked_level, GameState.current_level) else Color(0.45, 0.4, 0.45)
		for s in range(3):
			row.get_node("Stars").get_child(s).texture = load("res://Assets/Sprites/UI/star_full.png") if s < GameState.best_stars[i] else load("res://Assets/Sprites/UI/star_empty.png")
	pages.get_node("Map/Stats").text = "Sparks %d / %d     Time %s     Falls %d" % [GameState.level_sparks, GameState.level_sparks_total, GameState.format_time(GameState.level_time), GameState.level_deaths]
	# Abilities page
	var ab = pages.get_node("Abilities/List")
	for i in range(GameState.ABILITY_ORDER.size()):
		var id = GameState.ABILITY_ORDER[i]
		var row = ab.get_child(i)
		var info = GameState.ABILITIES[id]
		var has = GameState.has_ability(id)
		row.get_node("Icon").texture = load("res://Assets/Sprites/UI/icon_%s.png" % (id if has else "lock"))
		row.get_node("Name").text = info["name"] if has else "Locked"
		row.get_node("Key").text = info["key"] if has else ""
		row.get_node("Desc").text = info["desc"] if has else "Reclaim more fragments to unlock."
		row.modulate = Color(1, 1, 1) if has else Color(0.55, 0.5, 0.55)


func _on_music(v):
	GameState.settings["music"] = v / 100.0
	GameState.apply_settings()


func _on_sfx(v):
	GameState.settings["sfx"] = v / 100.0
	GameState.apply_settings()
	AudioManager.play_sfx("ui_move")


func _on_fullscreen(on):
	GameState.settings["fullscreen"] = on
	GameState.apply_settings()
