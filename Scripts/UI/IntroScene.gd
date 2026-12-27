extends Control
# ---------------------------------------------------------------------------
# Introduction Scene - a short cinematic that sets up the story.
# Cinematic techniques: slow Ken Burns pans/zooms, fades, a screen shake on
# the shattering, letterbox framing, typewriter narration, then Kael's vow.
# Esc / Enter (hold) skips.
# ---------------------------------------------------------------------------

const SLIDES = [
	{"bg": "ember", "text": "Emberhold was kept whole by six Wardens - ancient guardians bound to the elemental shrines that ring the kingdom.", "zoom": [1.0, 1.12], "pan": [0, -30]},
	{"bg": "forge", "text": "Each Warden channelled a fragment of the royal forge-heart: the artifact that powers the kingdom's shield, its seasons and its tides.", "zoom": [1.15, 1.0], "pan": [-40, 0]},
	{"bg": "forge", "text": "Then, in a single catastrophic night... the forge-heart SHATTERED.", "zoom": [1.0, 1.25], "pan": [0, 0], "shake": true},
	{"bg": "tide", "text": "Every Warden was corrupted by the fragment nearest them. Fire turned to scorched ruin. Water to flood. Stone to collapse.", "zoom": [1.1, 1.0], "pan": [40, 0], "montage": ["root", "tide", "stone", "gale"]},
	{"bg": "ember", "text": "Only one soul stood at the forge that night and was left untouched by the shards - Kael, a blacksmith's apprentice.", "zoom": [1.0, 1.1], "pan": [-20, -10], "kael": true},
]

var _i = -1
var _skip_hold = 0.0
var _typing = false
var _chars = 0.0
var _ending = false

onready var layers = [$Stage/L0, $Stage/L1, $Stage/L2]
onready var caption = $Caption
onready var stage = $Stage
onready var kael = $Stage/Kael
onready var dialogue = $DialogueBox


func _ready():
	AudioManager.play_music("intro", 1.5)
	caption.visible_characters = 0
	$Logo.modulate.a = 0
	kael.visible = false
	$Fade.color.a = 1.0
	_next()


func _set_bg(region):
	for i in range(3):
		layers[i].texture = load("res://Assets/Backgrounds/bg_%s_%d.png" % [region, i])


func _next():
	_i += 1
	if _i >= SLIDES.size():
		_finale()
		return
	var s = SLIDES[_i]
	_set_bg(s["bg"])
	kael.visible = s.has("kael")
	stage.rect_scale = Vector2.ONE * s["zoom"][0]
	stage.rect_position = Vector2.ZERO
	caption.text = s["text"]
	caption.visible_characters = 0
	_chars = 0.0
	_typing = true
	var tw = create_tween()
	tw.tween_property($Fade, "color:a", 0.0, 0.8)
	var tw2 = create_tween().set_parallel(true)
	tw2.tween_property(stage, "rect_scale", Vector2.ONE * s["zoom"][1], 6.0).set_trans(Tween.TRANS_SINE)
	tw2.tween_property(stage, "rect_position", Vector2(s["pan"][0], s["pan"][1]), 6.0).set_trans(Tween.TRANS_SINE)
	if s.has("shake"):
		yield(get_tree().create_timer(1.6), "timeout")
		AudioManager.play_sfx("boss_die")
		SceneManager.flash(Color(1, 0.5, 0.2, 0.9), 0.8)
		for k in range(14):
			stage.rect_position += Vector2(rand_range(-6, 6), rand_range(-6, 6))
			yield(get_tree().create_timer(0.04), "timeout")
	if s.has("montage"):
		for r in s["montage"]:
			yield(get_tree().create_timer(1.2), "timeout")
			if _i < SLIDES.size() and SLIDES[_i] == s:
				_set_bg(r)


func _process(delta):
	if _typing:
		_chars += delta * 38.0
		caption.visible_characters = int(_chars)
		if int(_chars) >= caption.text.length():
			_typing = false
			$Prompt.visible = true
	else:
		$Prompt.modulate.a = 0.5 + sin(OS.get_ticks_msec() / 200.0) * 0.5
	if Input.is_action_pressed("pause") or Input.is_key_pressed(KEY_ENTER):
		_skip_hold += delta
		$Skip.value = _skip_hold / 0.8 * 100
		if _skip_hold > 0.8 and not _ending:
			_end()
	else:
		_skip_hold = 0
		$Skip.value = 0


func _input(event):
	if _ending or dialogue.active:
		return
	if event.is_action_pressed("jump") or event.is_action_pressed("attack") or event.is_action_pressed("interact") or (event is InputEventMouseButton and event.pressed):
		if _typing:
			caption.visible_characters = -1
			_typing = false
			return
		$Prompt.visible = false
		AudioManager.play_sfx("ui_move")
		var tw = create_tween()
		tw.tween_property($Fade, "color:a", 1.0, 0.4)
		yield(tw, "finished")
		_next()


func _finale():
	_ending = true
	caption.text = ""
	$Prompt.visible = false
	_set_bg("ember")
	kael.visible = true
	create_tween().tween_property($Fade, "color:a", 0.0, 0.6)
	dialogue.start([
		{"name": "Kael", "text": "The forge is broken..."},
		{"name": "Kael", "text": "But I will make it whole again."},
	])
	yield(dialogue, "finished")
	AudioManager.play_sfx("shard")
	var tw = create_tween()
	tw.tween_property($Logo, "modulate:a", 1.0, 1.0)
	tw.tween_interval(1.8)
	yield(tw, "finished")
	_end()


func _end():
	_ending = true
	GameState.intro_seen = true
	GameState.save_game()
	if GameState.intro_next == "level":
		SceneManager.load_level(0)
	else:
		SceneManager.change_scene("res://Scenes/UI/MainMenu.tscn", 0.6)
