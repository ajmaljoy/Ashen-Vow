extends CanvasLayer
# Level results: time, sparks, enemies, falls, star rating (glory rewards)
# and achievements earned during the level.

const STAR_FULL = preload("res://Assets/Sprites/UI/star_full.png")
const STAR_EMPTY = preload("res://Assets/Sprites/UI/star_empty.png")

onready var root = $Root
var _result = {}


func _ready():
	pause_mode = Node.PAUSE_MODE_PROCESS
	root.visible = false
	$Root/Panel/Buttons/Continue.connect("pressed", self, "_continue")
	$Root/Panel/Buttons/Menu.connect("pressed", self, "_menu")


func root_visible():
	return root.visible


func show_results(r):
	_result = r
	var d = GameState.level_data(r["level"])
	root.visible = true
	$Root/Panel/Title.text = "LEVEL %d COMPLETE" % (r["level"] + 1)
	$Root/Panel/Sub.text = d["shard"] + " reclaimed"
	var stats = $Root/Panel/Stats
	stats.get_node("Time/Value").text = GameState.format_time(r["time"]) + "  (par " + GameState.format_time(r["par"]) + ")"
	stats.get_node("Sparks/Value").text = "%d / %d" % [r["sparks"], r["sparks_total"]]
	stats.get_node("Enemies/Value").text = str(r["kills"])
	stats.get_node("Falls/Value").text = str(r["deaths"])
	var stars = $Root/Panel/Stars
	for s in stars.get_children():
		s.texture = STAR_EMPTY
		s.rect_pivot_offset = Vector2(8, 8)
	var ach = $Root/Panel/Achievements
	if r["achievements"].size() > 0:
		var names = []
		for id in r["achievements"]:
			names.append(GameState.achievement_info(id)["title"])
		ach.text = "Achievements: " + ", ".join(names)
	else:
		ach.text = "Tip: collect 75% of sparks and finish without falling (or under par) for 3 stars."
	$Root/Dim.modulate.a = 0
	$Root/Panel.modulate.a = 0
	var tw = create_tween()
	tw.tween_property($Root/Dim, "modulate:a", 1.0, 0.4)
	tw.tween_property($Root/Panel, "modulate:a", 1.0, 0.3)
	yield(tw, "finished")
	AudioManager.play_sfx("victory")
	for i in range(r["stars"]):
		yield(get_tree().create_timer(0.35), "timeout")
		var st = stars.get_child(i)
		st.texture = STAR_FULL
		st.rect_scale = Vector2(2.2, 2.2)
		create_tween().tween_property(st, "rect_scale", Vector2.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		AudioManager.play_sfx("spark", 0.0, 0)
	$Root/Panel/Buttons/Continue.grab_focus()


func _continue():
	AudioManager.play_sfx("ui_select")
	var nxt = _result["level"] + 1
	if nxt < GameState.LEVELS.size():
		SceneManager.load_level(nxt)
	else:
		SceneManager.change_scene("res://Scenes/UI/EndGameScene.tscn")


func _menu():
	AudioManager.play_sfx("ui_back")
	SceneManager.change_scene("res://Scenes/UI/MainMenu.tscn")
