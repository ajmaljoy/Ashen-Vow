extends Node2D
# ---------------------------------------------------------------------------
# Shared controller for all six levels.
# Flow: title card -> explore (sparks, checkpoints, ability shrine) ->
# boss gate cinematic -> Warden fight -> shard reclaimed -> portal -> results.
# ---------------------------------------------------------------------------

export var level_index = 0
export(Array, String) var intro_lines = []      # "Name|Text" spoken on arrival
export(Array, String) var boss_lines = []       # spoken before the fight
export(Array, String) var victory_lines = []    # spoken after reclaiming the shard

onready var player = $Player
onready var camera = $GameCamera
onready var hud = $HUD
onready var dialogue = $DialogueBox
onready var world = $World
var boss = null
var portal = null
var gate = null
var _boss_started = false


func _ready():
	var data = GameState.level_data(level_index)
	GameState.current_level = level_index
	# Abilities from earlier Wardens are always available (also when a level is run directly from the editor).
	for k in range(level_index):
		GameState.grant_level_abilities(k, false)
	if level_index == GameState.LEVELS.size() - 1:
		GameState.grant_level_abilities(level_index, false)
	# Count sparks for the star rating (only once per attempt).
	GameState.level_sparks_total = get_tree().get_nodes_in_group("spark_total").size()
	var rect = world.get_used_rect()
	var bounds = Rect2(rect.position * 16, rect.size * 16)
	camera.set_limits(bounds)
	player.fall_limit = bounds.end.y + 40
	if GameState.checkpoint_pos != null:
		player.global_position = GameState.checkpoint_pos + Vector2(0, -2)
	for a in OS.get_cmdline_args():
		# QA only: --warp=<tileX>,<tileY> starts the player at that tile.
		if a.begins_with("--warp="):
			var t = a.substr(7).split(",")
			player.global_position = Vector2(int(t[0]) * 16 + 8, int(t[1]) * 16 + 16)
			GameState.checkpoint_pos = player.global_position
	player.last_safe_pos = player.global_position
	camera.target = player
	camera.snap_to_target()
	AudioManager.play_music(data["music"])
	boss = get_node_or_null("Boss")
	portal = get_node_or_null("Portal")
	gate = get_node_or_null("BossGate")
	var trig = get_node_or_null("BossTrigger")
	if trig:
		trig.connect("triggered", self, "_on_boss_trigger")
	if boss:
		boss.connect("defeated", self, "_on_boss_defeated")
		boss.connect("health_changed", hud, "set_boss_health")
		boss.connect("phase_changed", self, "_on_boss_phase")
		var al = get_node_or_null("ArenaLeft")
		var ar = get_node_or_null("ArenaRight")
		if al and ar:
			boss.arena_left = al.global_position.x
			boss.arena_right = ar.global_position.x
			boss.arena_top = al.global_position.y
	if portal:
		portal.connect("entered", self, "_on_portal")
	GameState.timer_running = true
	GameState.set_hearts(GameState.hearts)
	hud.refresh()
	_arrival()


func _arrival():
	var data = GameState.level_data(level_index)
	player.control_locked = true
	hud.show_title_card("LEVEL %d" % (level_index + 1), data["title"].to_upper(), data["area"])
	yield(get_tree().create_timer(1.6, false), "timeout")
	if GameState.checkpoint_pos == null and intro_lines.size() > 0:
		yield(play_dialogue(_parse(intro_lines)), "completed")
	player.control_locked = false
	GameState.set_objective("Cross the %s and find the Warden" % data["area"])


func _parse(lines):
	var out = []
	for l in lines:
		var p = l.split("|")
		out.append({"name": p[0], "text": p[1]})
	return out


# Coroutine: show dialogue and lock the player while it runs.
func play_dialogue(lines):
	var was = player.control_locked
	player.control_locked = true
	GameState.timer_running = false
	dialogue.start(lines)
	yield(dialogue, "finished")
	GameState.timer_running = true
	player.control_locked = was
	yield(get_tree(), "idle_frame")


func _unhandled_input(event):
	# Demonstration shortcuts for the tutor demo (documented in README).
	if event.is_action_pressed("debug_boss") and boss and not _boss_started:
		var t = get_node_or_null("BossTrigger")
		if t:
			player.global_position = t.global_position + Vector2(-40, 0)
			camera.snap_to_target()
	if event.is_action_pressed("debug_win"):
		if boss and not boss.dead:
			if not _boss_started:
				_on_boss_trigger()
				yield(get_tree().create_timer(4.0, false), "timeout")
			boss.take_hit(boss.hp, boss.global_position, "debug")


# ------------------------------------------------------------------ boss flow
func _on_boss_trigger():
	if _boss_started or boss == null:
		return
	_boss_started = true
	var data = GameState.level_data(level_index)
	player.control_locked = true
	player.velocity.x = 0
	player.in_boss = true
	GameState.boss_damage_taken = 0
	if gate:
		gate.close()
	AudioManager.stop_music(0.8)
	hud.letterbox(true)
	yield(get_tree().create_timer(0.6, false), "timeout")
	camera.pan_to(boss.global_position + Vector2(0, -40))
	yield(get_tree().create_timer(1.0, false), "timeout")
	boss.sprite.play("windup")
	AudioManager.play_sfx("boss_roar")
	camera.shake(6.0, 1.0)
	hud.show_boss_title(boss.boss_name.to_upper(), data["area"])
	yield(get_tree().create_timer(2.2, false), "timeout")
	boss.sprite.play("idle")
	camera.release()
	if boss_lines.size() > 0:
		yield(play_dialogue(_parse(boss_lines)), "completed")
	hud.letterbox(false)
	AudioManager.play_music("forge" if boss.final_boss else "boss", 0.3)
	hud.show_boss_bar(boss.boss_name)
	GameState.set_objective("Defeat the %s" % boss.boss_name)
	player.control_locked = false
	boss.activate()


func _on_boss_phase(p):
	if boss.final_boss:
		hud.show_message("THE FORGE-HEART BURNS HOTTER! (PHASE %d)" % p)
	else:
		hud.show_message("THE WARDEN IS ENRAGED!")


func _on_boss_defeated():
	GameState.boss_beaten()
	hud.hide_boss_bar()
	player.in_boss = false
	var data = GameState.level_data(level_index)
	var shard = preload("res://Scenes/Objects/Shard.tscn").instance()
	shard.shard_id = data["id"]
	shard.position = Vector2(boss.global_position.x, boss.global_position.y - 12)
	add_child(shard)
	shard.connect("collected", self, "_on_shard_collected")
	GameState.set_objective("Claim %s" % data["shard"])


func _on_shard_collected():
	var data = GameState.level_data(level_index)
	GameState.collect_shard(data["id"])
	AudioManager.play_sfx("shard")
	SceneManager.flash(Color(data["color"].r, data["color"].g, data["color"].b, 0.5), 0.6)
	hud.show_fragment_banner(data["shard"], data["id"])
	player.control_locked = true
	yield(get_tree().create_timer(2.6, false), "timeout")
	if victory_lines.size() > 0:
		yield(play_dialogue(_parse(victory_lines)), "completed")
	if level_index == GameState.LEVELS.size() - 1:
		# Final level: the kingdom is reforged -> End Game scene.
		GameState.complete_level()
		SceneManager.change_scene("res://Scenes/UI/EndGameScene.tscn", 1.2)
		return
	AudioManager.play_music("victory", 1.0)
	player.control_locked = false
	if portal:
		camera.pan_to(portal.global_position)
		portal.open_portal()
		yield(get_tree().create_timer(1.2, false), "timeout")
		camera.release()
	GameState.set_objective("Step into the portal")
	hud.show_message("A PORTAL HAS OPENED")


func _on_portal():
	player.control_locked = true
	player.velocity = Vector2.ZERO
	var tw = create_tween().set_parallel(true)
	tw.tween_property(player, "global_position", portal.global_position + Vector2(0, 16), 0.5)
	tw.tween_property(player, "scale", Vector2(0.1, 0.1), 0.6)
	tw.tween_property(player, "rotation", 6.0, 0.6)
	AudioManager.play_sfx("portal")
	yield(tw, "finished")
	player.visible = false
	var result = GameState.complete_level()
	$LevelComplete.show_results(result)
