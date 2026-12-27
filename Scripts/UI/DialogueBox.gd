extends CanvasLayer
# Typewriter dialogue box with speaker portrait (Story / Dialogue design).

signal finished

const KAEL = preload("res://Assets/Sprites/Player/kael_portrait.png")

var _lines = []
var _i = 0
var _typing = false
var _chars = 0.0
var _blip = 0
var active = false

onready var panel = $Root/Panel
onready var portrait = $Root/Panel/Portrait
onready var name_label = $Root/Panel/Name
onready var text = $Root/Panel/Text
onready var arrow = $Root/Panel/Arrow


func _ready():
	pause_mode = Node.PAUSE_MODE_PROCESS
	$Root.visible = false


func start(lines):
	_lines = lines
	_i = 0
	active = true
	$Root.visible = true
	panel.modulate.a = 0
	create_tween().tween_property(panel, "modulate:a", 1.0, 0.2)
	_show_line()


func _portrait_for(name):
	if name == "Kael":
		return KAEL
	var region = GameState.level_data()["id"]
	var a = AtlasTexture.new()
	if name.begins_with("Warden"):
		var sz = 96 if region == "forge" else 80
		a.atlas = load("res://Assets/Sprites/Bosses/%s_boss.png" % region)
		a.region = Rect2(sz * 0.25, 0, sz * 0.5, sz * 0.5)
	else:
		a.atlas = load("res://Assets/Sprites/Props/shard_%s.png" % region)
		a.region = Rect2(0, 0, 16, 16)
	return a


func _show_line():
	var l = _lines[_i]
	name_label.text = l["name"]
	portrait.texture = _portrait_for(l["name"])
	name_label.add_color_override("font_color", Color("ff9a4a") if l["name"] == "Kael" else Color("c0a0ff"))
	text.text = l["text"]
	text.visible_characters = 0
	_chars = 0.0
	_typing = true
	arrow.visible = false


func _process(delta):
	if not active:
		return
	if _typing:
		_chars += delta * 45.0
		var n = int(_chars)
		if n != text.visible_characters:
			text.visible_characters = n
			_blip += 1
			if _blip % 3 == 0:
				AudioManager.play_sfx("blip", 0.2, -10)
		if n >= text.text.length():
			_typing = false
			arrow.visible = true
	else:
		arrow.rect_position.y = 70 + sin(OS.get_ticks_msec() / 150.0) * 2


func _input(event):
	if not active:
		return
	var adv = event.is_action_pressed("interact") or event.is_action_pressed("jump") or event.is_action_pressed("attack") or event.is_action_pressed("ui_accept")
	if not adv:
		return
	get_tree().set_input_as_handled()
	if _typing:
		text.visible_characters = -1
		_typing = false
		arrow.visible = true
		return
	_i += 1
	if _i >= _lines.size():
		active = false
		var tw = create_tween()
		tw.tween_property(panel, "modulate:a", 0.0, 0.15)
		yield(tw, "finished")
		$Root.visible = false
		emit_signal("finished")
	else:
		AudioManager.play_sfx("ui_move", 0.0, -8)
		_show_line()
