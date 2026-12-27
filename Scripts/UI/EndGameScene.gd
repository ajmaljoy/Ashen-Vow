extends Control
# ---------------------------------------------------------------------------
# End Game Scene - the six fragments orbit and fuse into the forge-heart,
# Kael's closing words, final rank + statistics, then the credits roll.
# ---------------------------------------------------------------------------

const RANKS = [[17, "Master of the Forge"], [13, "Royal Smith"], [9, "Journeyman"], [0, "Apprentice"]]

var _t = 0.0
var _orbit = true
var _radius = 90.0

onready var shards = $Forge/Shards
onready var dialogue = $DialogueBox


func _ready():
	AudioManager.play_music("victory", 1.5)
	$Results.modulate.a = 0
	$Credits.visible = false
	$Buttons.visible = false
	$Title.modulate.a = 0
	for i in range(shards.get_child_count()):
		var s = shards.get_child(i)
		s.play("default")
	$Forge/Heart.modulate.a = 0
	_sequence()


func _process(delta):
	_t += delta
	if _orbit:
		for i in range(shards.get_child_count()):
			var a = _t * 1.2 + i * TAU / 6.0
			shards.get_child(i).position = Vector2(cos(a), sin(a) * 0.6) * _radius
	if $Credits.visible:
		$Credits.rect_position.y -= delta * 22
		if $Credits.rect_position.y < -$Credits.rect_size.y + 40:
			$Credits.rect_position.y = 360


func _sequence():
	yield(get_tree().create_timer(1.0), "timeout")
	var tw = create_tween()
	tw.tween_property(self, "_radius", 0.0, 3.0).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	yield(tw, "finished")
	_orbit = false
	shards.visible = false
	AudioManager.play_sfx("shard")
	SceneManager.flash(Color(1, 0.9, 0.6, 1), 1.0)
	$Forge/Heart.modulate.a = 1
	$Forge/Glow.emitting = true
	var tw2 = create_tween()
	tw2.tween_property($Forge/Heart, "scale", Vector2(3, 3), 0.6).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw2.tween_property($Title, "modulate:a", 1.0, 1.0)
	yield(tw2, "finished")
	yield(get_tree().create_timer(1.0), "timeout")
	dialogue.start([
		{"name": "Kael", "text": "Six shards... one heart. The forge burns again."},
		{"name": "Kael", "text": "The Wardens are free. Emberhold's shield, its seasons and its tides - all restored."},
		{"name": "Kael", "text": "I was only an apprentice. Now... a kingdom forged again."},
	])
	yield(dialogue, "finished")
	_show_results()


func _show_results():
	var stars = GameState.total_stars()
	var rank = "Apprentice"
	for r in RANKS:
		if stars >= r[0]:
			rank = r[1]
			break
	$Results/Rank.text = "RANK: " + rank.to_upper()
	$Results/Stats.text = "Total stars  %d / 18\nFragments  %d / 6\nSparks  %d\nEnemies defeated  %d\nFalls  %d\nPlay time  %s\nAchievements  %d / %d" % [
		stars, GameState.shards.size(), GameState.total_sparks, GameState.total_kills, GameState.total_deaths,
		GameState.format_time(GameState.play_time), GameState.achievements.size(), GameState.ACHIEVEMENTS.size()]
	var tw = create_tween()
	tw.tween_property($Forge, "position:x", 160.0, 0.8).set_trans(Tween.TRANS_QUAD)
	tw.parallel().tween_property($Title, "modulate:a", 0.0, 0.5)
	tw.tween_property($Results, "modulate:a", 1.0, 0.6)
	yield(tw, "finished")
	$Buttons.visible = true
	$Buttons/Rewards.connect("pressed", self, "_rewards")
	$Buttons/Credits.connect("pressed", self, "_credits")
	$Buttons/Menu.connect("pressed", self, "_menu")
	$Buttons/Rewards.grab_focus()


func _credits():
	AudioManager.play_sfx("ui_select")
	$Results.visible = false
	$Forge.visible = false
	$Credits.visible = true
	$Credits.rect_position.y = 360


func _rewards():
	AudioManager.play_sfx("ui_select")
	SceneManager.change_scene("res://Scenes/UI/RewardsScene.tscn")


func _menu():
	AudioManager.play_sfx("ui_back")
	SceneManager.change_scene("res://Scenes/UI/MainMenu.tscn")
