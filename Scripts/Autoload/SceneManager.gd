extends CanvasLayer
# ---------------------------------------------------------------------------
# SceneManager (autoload)
# - Fade-to-black transitions between every scene (cinematic continuity).
# - Routes level loads through the Loading Scene (threaded/interactive load).
# - Shows achievement toasts on top of everything.
# ---------------------------------------------------------------------------

const LOADING_SCENE = "res://Scenes/UI/LoadingScene.tscn"

var target_scene = ""          # read by the Loading Scene
var target_title = ""
var _fade
var _busy = false
var _toast_queue = []
var _toast_showing = false
var _toast
var _font = preload("res://Resources/Fonts/ui.tres")
var _font_title = preload("res://Resources/Fonts/title.tres")


func _ready():
	layer = 100
	pause_mode = Node.PAUSE_MODE_PROCESS
	_fade = ColorRect.new()
	_fade.color = Color(0, 0, 0, 0)
	_fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_fade.anchor_right = 1
	_fade.anchor_bottom = 1
	add_child(_fade)
	_build_toast()
	GameState.connect("achievement_unlocked", self, "_on_achievement")
	_check_test_args()


# ---------------------------------------------------------------- automated testing
# Usage: godot --path . <scene> --shot=<file.png> --delay=<seconds>
# Captures the screen after a delay and quits (used for QA screenshots only).
func _check_test_args():
	var shot = ""
	var delay = 3.0
	for a in OS.get_cmdline_args():
		if a.begins_with("--shot="):
			shot = a.substr(7)
		elif a.begins_with("--delay="):
			delay = float(a.substr(8))
	if shot == "":
		return
	yield(get_tree().create_timer(delay, true), "timeout")
	var img = get_viewport().get_texture().get_data()
	img.flip_y()
	img.save_png(shot)
	get_tree().quit()


func change_scene(path, fade_time = 0.35):
	if _busy:
		return
	_busy = true
	_fade.mouse_filter = Control.MOUSE_FILTER_STOP
	var tw = create_tween()
	tw.tween_property(_fade, "color:a", 1.0, fade_time)
	yield(tw, "finished")
	get_tree().paused = false
	_slowmo_end = 0
	_hitstop_end = 0
	_slowmo_scale = 1.0
	Engine.time_scale = 1.0
	if path is PackedScene:
		get_tree().change_scene_to(path)
	else:
		get_tree().change_scene(path)
	yield(get_tree(), "idle_frame")
	var tw2 = create_tween()
	tw2.tween_property(_fade, "color:a", 0.0, fade_time)
	yield(tw2, "finished")
	_fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_busy = false


func load_level(index):
	GameState.reset_level_attempt(index)
	var data = GameState.level_data(index)
	target_scene = data["scene"]
	target_title = "LEVEL %d - %s" % [index + 1, data["title"].to_upper()]
	change_scene(LOADING_SCENE)


func load_with_screen(path, title):
	target_scene = path
	target_title = title
	change_scene(LOADING_SCENE)


func reload_level_from_checkpoint():
	# Keeps checkpoint + collected pickups; restores hearts.
	GameState.set_hearts(GameState.MAX_HEARTS)
	change_scene(GameState.level_data()["scene"])


var _hitstop_end = 0
var _slowmo_end = 0
var _slowmo_scale = 1.0


func hitstop(ms):
	# Freeze-frame on impact: makes every hit feel heavy.
	Engine.time_scale = 0.05
	_hitstop_end = OS.get_ticks_msec() + ms


func slowmo(scale, seconds):
	_slowmo_scale = scale
	_slowmo_end = OS.get_ticks_msec() + int(seconds * 1000)
	Engine.time_scale = scale


func _process(_delta):
	var now = OS.get_ticks_msec()
	if _hitstop_end > 0 and now >= _hitstop_end:
		_hitstop_end = 0
		Engine.time_scale = _slowmo_scale if now < _slowmo_end else 1.0
	if _slowmo_end > 0 and now >= _slowmo_end and _hitstop_end == 0:
		_slowmo_end = 0
		_slowmo_scale = 1.0
		Engine.time_scale = 1.0


func flash(color = Color(1, 1, 1, 0.8), time = 0.25):
	var r = ColorRect.new()
	r.color = color
	r.anchor_right = 1
	r.anchor_bottom = 1
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(r)
	var tw = create_tween()
	tw.tween_property(r, "color:a", 0.0, time)
	tw.tween_callback(r, "queue_free")


# ---------------------------------------------------------------- toasts
func _build_toast():
	_toast = PanelContainer.new()
	_toast.theme = preload("res://Resources/theme.tres")
	_toast.rect_position = Vector2(640, 8)
	_toast.rect_min_size = Vector2(200, 40)
	var h = HBoxContainer.new()
	h.name = "HBoxContainer"
	h.add_constant_override("separation", 8)
	_toast.add_child(h)
	var icon = TextureRect.new()
	icon.texture = preload("res://Assets/Sprites/UI/trophy.png")
	icon.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
	h.add_child(icon)
	var v = VBoxContainer.new()
	v.name = "VBoxContainer"
	v.add_constant_override("separation", 0)
	h.add_child(v)
	var l1 = Label.new()
	l1.name = "Head"
	l1.text = "ACHIEVEMENT UNLOCKED"
	l1.add_font_override("font", _font)
	l1.add_color_override("font_color", Color("ffd040"))
	v.add_child(l1)
	var l2 = Label.new()
	l2.name = "Body"
	l2.add_font_override("font", _font_title)
	v.add_child(l2)
	add_child(_toast)
	_toast.visible = false


func show_toast(title, head = "ACHIEVEMENT UNLOCKED", sfx = "achievement"):
	_toast_queue.append([title, head, sfx])
	if not _toast_showing:
		_next_toast()


func _on_achievement(id):
	show_toast(GameState.achievement_info(id)["title"])


func _next_toast():
	if _toast_queue.empty():
		_toast_showing = false
		return
	_toast_showing = true
	var item = _toast_queue.pop_front()
	_toast.get_node("HBoxContainer/VBoxContainer/Body").text = item[0]
	_toast.get_node("HBoxContainer/VBoxContainer/Head").text = item[1]
	_toast.visible = true
	_toast.rect_position = Vector2(648, 8)
	AudioManager.play_sfx(item[2])
	var tw = create_tween()
	tw.tween_property(_toast, "rect_position:x", 640 - _toast.rect_size.x - 8, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_interval(2.4)
	tw.tween_property(_toast, "rect_position:x", 648.0, 0.3).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_callback(self, "_next_toast")
