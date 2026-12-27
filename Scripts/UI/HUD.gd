extends CanvasLayer
# ---------------------------------------------------------------------------
# In-game HUD (layout from the Part One HUD design):
#  top-left  : Kael avatar + hearts ("am I alive?") + sparks + objective
#  top-right : fragment counter ("how far am I?")
#  top-centre: Warden health bar (boss fights only)
#  bottom-left: current ability ("what can I do?")
# Plus feedback layers: messages, title cards, letterbox, fragment banner.
# ---------------------------------------------------------------------------

const HEART_FULL = preload("res://Assets/Sprites/UI/heart_full.png")
const HEART_EMPTY = preload("res://Assets/Sprites/UI/heart_empty.png")

onready var hearts = $Root/TopLeft/Hearts
onready var spark_label = $Root/TopLeft/SparkLabel
onready var objective = $Root/TopLeft/Objective
onready var shard_label = $Root/TopRight/ShardLabel
onready var shard_icon = $Root/TopRight/ShardIcon
onready var ability_icon = $Root/AbilityBox/Icon
onready var ability_label = $Root/AbilityBox/Label
onready var message = $Root/Message
onready var boss_bar = $Root/BossBar
onready var title_card = $Root/TitleCard
onready var boss_title = $Root/BossTitle
onready var banner = $Root/FragmentBanner
onready var lb_top = $Root/LetterTop
onready var lb_bottom = $Root/LetterBottom

var _msg_tw
var _hp_shown = 0.0


func _ready():
	add_to_group("hud")
	GameState.connect("hearts_changed", self, "_on_hearts")
	GameState.connect("sparks_changed", self, "_on_sparks")
	GameState.connect("shards_changed", self, "_on_shards")
	GameState.connect("ability_unlocked", self, "_on_ability")
	GameState.connect("objective_changed", self, "_on_objective")
	message.modulate.a = 0
	title_card.modulate.a = 0
	boss_title.modulate.a = 0
	banner.modulate.a = 0
	boss_bar.visible = false
	refresh()


func refresh():
	_on_hearts(GameState.hearts, GameState.MAX_HEARTS)
	_on_sparks(GameState.level_sparks)
	_on_shards(GameState.shards.size())
	_on_ability("")
	var lvl = GameState.level_data()
	shard_icon.texture = _shard_tex(lvl["id"])


func _shard_tex(id):
	var a = AtlasTexture.new()
	a.atlas = load("res://Assets/Sprites/Props/shard_%s.png" % id)
	a.region = Rect2(0, 0, 16, 16)
	return a


func _on_hearts(h, m):
	for i in range(hearts.get_child_count()):
		var t = hearts.get_child(i)
		var full = i < h
		if t.texture == HEART_FULL and not full:
			# pop animation when a heart is lost
			t.rect_pivot_offset = Vector2(5, 5)
			var tw = create_tween()
			tw.tween_property(t, "rect_scale", Vector2(1.6, 1.6), 0.08)
			tw.tween_property(t, "rect_scale", Vector2.ONE, 0.15)
		t.texture = HEART_FULL if full else HEART_EMPTY


func _on_sparks(n):
	spark_label.text = "%d / %d" % [n, GameState.level_sparks_total]


func _on_shards(n):
	shard_label.text = "%d/6" % n
	var tw = create_tween()
	shard_icon.rect_pivot_offset = Vector2(8, 8)
	tw.tween_property(shard_icon, "rect_scale", Vector2(1.5, 1.5), 0.1)
	tw.tween_property(shard_icon, "rect_scale", Vector2.ONE, 0.2)


func _on_ability(_a):
	var id = GameState.current_ability_id()
	var name = "All Abilities" if id == "all" else GameState.ABILITIES[id]["name"]
	if id != "all" and not GameState.has_ability(id):
		id = "hammer"
		name = "Forge Hammer"
	ability_icon.texture = load("res://Assets/Sprites/UI/icon_%s.png" % id)
	ability_label.text = name


func _on_objective(t):
	objective.text = "> " + t
	objective.modulate = Color(1, 0.85, 0.4)
	create_tween().tween_property(objective, "modulate", Color(1, 1, 1, 0.85), 1.2)


func show_message(t, time = 2.2):
	message.text = t
	if _msg_tw:
		_msg_tw.kill()
	_msg_tw = create_tween()
	_msg_tw.tween_property(message, "modulate:a", 1.0, 0.15)
	_msg_tw.tween_interval(time)
	_msg_tw.tween_property(message, "modulate:a", 0.0, 0.4)


func show_title_card(small, big, sub):
	$Root/TitleCard/Small.text = small
	$Root/TitleCard/Big.text = big
	$Root/TitleCard/Sub.text = sub
	var tw = create_tween()
	tw.tween_property(title_card, "modulate:a", 1.0, 0.5)
	tw.tween_interval(2.0)
	tw.tween_property(title_card, "modulate:a", 0.0, 0.8)


func letterbox(on):
	var h = 34.0 if on else 0.0
	var tw = create_tween().set_parallel(true)
	tw.tween_property(lb_top, "rect_size:y", h, 0.5)
	tw.tween_property(lb_bottom, "rect_position:y", 360.0 - h, 0.5)
	tw.tween_property($Root/TopLeft, "modulate:a", 0.0 if on else 1.0, 0.3)
	tw.tween_property($Root/TopRight, "modulate:a", 0.0 if on else 1.0, 0.3)
	tw.tween_property($Root/AbilityBox, "modulate:a", 0.0 if on else 1.0, 0.3)


func show_boss_title(name, sub):
	$Root/BossTitle/Big.text = name
	$Root/BossTitle/Sub.text = sub
	boss_title.rect_scale = Vector2(1.3, 1.3)
	var tw = create_tween()
	tw.tween_property(boss_title, "modulate:a", 1.0, 0.25)
	tw.parallel().tween_property(boss_title, "rect_scale", Vector2.ONE, 0.4).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_interval(1.6)
	tw.tween_property(boss_title, "modulate:a", 0.0, 0.5)


func show_boss_bar(name):
	$Root/BossBar/Name.text = name.to_upper()
	boss_bar.visible = true
	boss_bar.modulate.a = 0
	$Root/BossBar/Bar.value = 0
	var tw = create_tween()
	tw.tween_property(boss_bar, "modulate:a", 1.0, 0.3)
	tw.tween_property($Root/BossBar/Bar, "value", 100.0, 0.8)


func set_boss_health(hp, max_hp):
	var v = 100.0 * hp / max(1, max_hp)
	var tw = create_tween()
	tw.tween_property($Root/BossBar/Bar, "value", v, 0.15)
	$Root/BossBar/Lag.value = max($Root/BossBar/Lag.value, v)
	tw.parallel().tween_property($Root/BossBar/Lag, "value", v, 0.6).set_delay(0.3)


func hide_boss_bar():
	create_tween().tween_property(boss_bar, "modulate:a", 0.0, 0.5)


func show_fragment_banner(name, id):
	$Root/FragmentBanner/Icon.texture = _shard_tex(id)
	$Root/FragmentBanner/Name.text = name
	banner.rect_position.y = 300
	var tw = create_tween()
	tw.tween_property(banner, "modulate:a", 1.0, 0.3)
	tw.parallel().tween_property(banner, "rect_position:y", 272.0, 0.4).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_interval(2.6)
	tw.tween_property(banner, "modulate:a", 0.0, 0.5)
