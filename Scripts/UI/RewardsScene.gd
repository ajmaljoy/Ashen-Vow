extends Control
# Rewards / Achievement Scene: trophies, best stars per level and lifetime stats.

const TROPHY = preload("res://Assets/Sprites/UI/trophy.png")
const TROPHY_LOCKED = preload("res://Assets/Sprites/UI/trophy_locked.png")


func _ready():
	$Back.connect("pressed", self, "_back")
	var grid = $Panel/Grid
	for i in range(GameState.ACHIEVEMENTS.size()):
		var a = GameState.ACHIEVEMENTS[i]
		var card = grid.get_child(i)
		var got = GameState.achievements.has(a["id"])
		card.get_node("Icon").texture = TROPHY if got else TROPHY_LOCKED
		card.get_node("Title").text = a["title"]
		card.get_node("Desc").text = a["desc"]
		card.modulate = Color(1, 1, 1) if got else Color(0.6, 0.55, 0.6)
		card.get_node("Title").add_color_override("font_color", Color("ffd040") if got else Color("8a7a80"))
		# staggered pop-in
		card.rect_pivot_offset = card.rect_size / 2
		card.rect_scale = Vector2(0.8, 0.8)
		card.modulate.a = 0
		var tw = create_tween()
		tw.tween_interval(0.04 * i)
		tw.tween_property(card, "modulate:a", 1.0, 0.2)
		tw.parallel().tween_property(card, "rect_scale", Vector2.ONE, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	var stars = $Side/Levels
	for i in range(6):
		var row = stars.get_child(i)
		row.get_node("Name").text = "%d. %s" % [i + 1, GameState.LEVELS[i]["area"]]
		for s in range(3):
			row.get_node("Stars").get_child(s).texture = load("res://Assets/Sprites/UI/star_full.png") if s < GameState.best_stars[i] else load("res://Assets/Sprites/UI/star_empty.png")
	$Side/Stats.text = "Achievements  %d / %d\nStars  %d / 18\nFragments  %d / 6\nSparks collected  %d\nEnemies defeated  %d\nFalls  %d\nPlay time  %s" % [
		GameState.achievements.size(), GameState.ACHIEVEMENTS.size(), GameState.total_stars(), GameState.shards.size(),
		GameState.total_sparks, GameState.total_kills, GameState.total_deaths, GameState.format_time(GameState.play_time)]
	$Panel/Header/Count.text = "%d / %d UNLOCKED" % [GameState.achievements.size(), GameState.ACHIEVEMENTS.size()]
	$Back.grab_focus()


func _unhandled_input(event):
	if event.is_action_pressed("pause"):
		_back()


func _back():
	AudioManager.play_sfx("ui_back")
	SceneManager.change_scene("res://Scenes/UI/MainMenu.tscn")
