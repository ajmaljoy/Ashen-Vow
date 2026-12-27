extends Node
# ---------------------------------------------------------------------------
# GameState (autoload)
# Holds all persistent progress for Ashen Vow: level data, run statistics,
# abilities, shards (fragments), achievements and settings. Saved to disk with
# ConfigFile so rewards persist between play sessions.
# ---------------------------------------------------------------------------

signal hearts_changed(hearts, max_hearts)
signal sparks_changed(sparks)
signal shards_changed(count)
signal ability_unlocked(ability_id)
signal achievement_unlocked(id)
signal objective_changed(text)

const SAVE_PATH = "user://ashenvow_save.cfg"
const MAX_HEARTS = 3

# Level table: one entry per Warden. Scene paths are loaded through the Loading Scene.
const LEVELS = [
	{"id": "ember", "title": "Warden of Ember", "area": "Forge District", "scene": "res://Scenes/Levels/Level1_Ember.tscn",
	 "ability": "dash", "shard": "The Ember Shard", "color": Color("ff6a2a"), "music": "ember", "par_time": 240},
	{"id": "root", "title": "Warden of Root", "area": "Overgrown Greenhouse", "scene": "res://Scenes/Levels/Level2_Root.tscn",
	 "ability": "climb", "shard": "The Root Shard", "color": Color("6ad040"), "music": "root", "par_time": 260},
	{"id": "tide", "title": "Warden of Tide", "area": "Flooded Harbour", "scene": "res://Scenes/Levels/Level3_Tide.tscn",
	 "ability": "swim", "shard": "The Tide Shard", "color": Color("3aa0ff"), "music": "tide", "par_time": 280},
	{"id": "stone", "title": "Warden of Stone", "area": "Collapsed Mountain Pass", "scene": "res://Scenes/Levels/Level4_Stone.tscn",
	 "ability": "shieldbreak", "shard": "The Stone Shard", "color": Color("c8b8a0"), "music": "stone", "par_time": 300},
	{"id": "gale", "title": "Warden of Gale", "area": "Broken Sky-Bridges", "scene": "res://Scenes/Levels/Level5_Gale.tscn",
	 "ability": "windgust", "shard": "The Gale Shard", "color": Color("d0d8ff"), "music": "gale", "par_time": 300},
	{"id": "forge", "title": "Warden of the Forge-Heart", "area": "Shattered Throne Room", "scene": "res://Scenes/Levels/Level6_ForgeHeart.tscn",
	 "ability": "all", "shard": "The Forge-Heart", "color": Color("ffc020"), "music": "forge", "par_time": 330},
]

const ABILITIES = {
	"hammer": {"name": "Forge Hammer", "key": "J / Left Click", "desc": "A heavy hammer swing for close-range enemies."},
	"dash": {"name": "Dash", "key": "Shift", "desc": "Burst forward through danger. You cannot be hurt while dashing."},
	"firestrike": {"name": "Fire Strike", "key": "K / Right Click", "desc": "A powerful fire-infused hammer attack that hurls flame."},
	"climb": {"name": "Climb", "key": "W / Up on vines", "desc": "Grab hanging vines and climb up or down them."},
	"swim": {"name": "Swim", "key": "Space / W in water", "desc": "Dive and swim freely through flooded areas."},
	"shieldbreak": {"name": "Shield Break", "key": "Q", "desc": "A charged slam that shatters shields and cracked stone."},
	"windgust": {"name": "Wind Gust", "key": "Hold Space in air", "desc": "Glide on the wind and ride rising updrafts."},
}
const ABILITY_ORDER = ["hammer", "dash", "firestrike", "climb", "swim", "shieldbreak", "windgust"]

const ACHIEVEMENTS = [
	{"id": "first_strike", "title": "First Strike", "desc": "Defeat your first enemy."},
	{"id": "apprentice", "title": "Apprentice No More", "desc": "Clear the Forge District."},
	{"id": "untouchable", "title": "Untouchable", "desc": "Beat a Warden unharmed."},
	{"id": "collector", "title": "Spark Collector", "desc": "Every spark in one level."},
	{"id": "iron_will", "title": "Iron Will", "desc": "Clear a level, no falls."},
	{"id": "swift", "title": "Swift as Flame", "desc": "Beat a level's par time."},
	{"id": "shard_seeker", "title": "Shard Seeker", "desc": "Reclaim three fragments."},
	{"id": "slayer", "title": "Warden's Bane", "desc": "Defeat 50 enemies."},
	{"id": "hoarder", "title": "Ember Hoarder", "desc": "Collect 250 sparks."},
	{"id": "lore", "title": "Lore Keeper", "desc": "Read 12 signboards."},
	{"id": "three_star", "title": "Master Smith", "desc": "3 stars on any level."},
	{"id": "forged", "title": "A Kingdom Forged Again", "desc": "Defeat the final Warden."},
]

# ---------------- persistent progress ----------------
var unlocked_level = 0          # highest level index the player may enter
var shards = []                 # ids of reclaimed fragments
var abilities = ["hammer"]      # unlocked abilities
var achievements = {}           # id -> true
var best_stars = [0, 0, 0, 0, 0, 0]
var best_times = [0, 0, 0, 0, 0, 0]
var total_sparks = 0
var total_kills = 0
var total_deaths = 0
var signs_read = {}
var play_time = 0.0
var game_completed = false
var intro_seen = false
var settings = {"music": 0.8, "sfx": 0.9, "fullscreen": false}

# ---------------- current level run ----------------
var current_level = 0
var hearts = MAX_HEARTS
var level_time = 0.0
var level_sparks = 0
var level_sparks_total = 0
var level_kills = 0
var level_deaths = 0
var level_damage_taken = 0
var boss_damage_taken = 0
var level_collected = {}        # node paths of pickups already taken this attempt
var checkpoint_pos = null       # Vector2 or null
var boss_defeated = false
var score = 0
var timer_running = false
var last_level_result = {}
var new_achievements = []       # unlocked during the current level (shown on results)
var intro_next = "menu"         # where the Intro Scene goes when finished: "menu" or "level"


func _ready():
	pause_mode = Node.PAUSE_MODE_PROCESS
	load_game()
	apply_settings()


func _process(delta):
	if timer_running and not get_tree().paused:
		level_time += delta
		play_time += delta


# ---------------------------------------------------------------- levels
func level_data(i = -1):
	if i < 0:
		i = current_level
	return LEVELS[clamp(i, 0, LEVELS.size() - 1)]


func new_game():
	unlocked_level = 0
	shards = []
	abilities = ["hammer"]
	game_completed = false
	reset_level_attempt(0)
	save_game()


func reset_level_attempt(i):
	# Called when a level is entered from a menu / next-level portal.
	current_level = i
	hearts = MAX_HEARTS
	level_time = 0.0
	level_sparks = 0
	level_kills = 0
	level_deaths = 0
	level_damage_taken = 0
	boss_damage_taken = 0
	level_collected = {}
	checkpoint_pos = null
	boss_defeated = false
	new_achievements = []
	# Make sure abilities from earlier levels are always available (level select).
	for k in range(i + 1):
		grant_level_abilities(k, false)


func grant_level_abilities(i, announce = true):
	var ab = LEVELS[i]["ability"]
	if ab == "all":
		for a in ABILITY_ORDER:
			unlock_ability(a, false)
		return
	unlock_ability(ab, announce)
	if i >= 1:
		unlock_ability("firestrike", false)


func unlock_ability(a, announce = true):
	if not a in abilities:
		abilities.append(a)
		if announce:
			emit_signal("ability_unlocked", a)


func has_ability(a):
	return a in abilities


func current_ability_id():
	# The headline ability shown in the HUD (matches the level's theme).
	var ab = level_data()["ability"]
	if current_level == 0 and has_ability("firestrike"):
		return "firestrike"
	return ab


# ---------------------------------------------------------------- run events
func set_hearts(v):
	hearts = int(clamp(v, 0, MAX_HEARTS))
	emit_signal("hearts_changed", hearts, MAX_HEARTS)


func damage(amount, in_boss = false):
	level_damage_taken += amount
	if in_boss:
		boss_damage_taken += amount
	set_hearts(hearts - amount)


func heal(amount):
	set_hearts(hearts + amount)


func add_spark(path):
	level_collected[path] = true
	level_sparks += 1
	total_sparks += 1
	score += 10
	emit_signal("sparks_changed", level_sparks)
	if total_sparks >= 250:
		unlock_achievement("hoarder")


func mark_collected(path):
	level_collected[path] = true


func is_collected(path):
	return level_collected.has(path)


func add_kill():
	level_kills += 1
	total_kills += 1
	score += 25
	unlock_achievement("first_strike")
	if total_kills >= 50:
		unlock_achievement("slayer")


func register_death():
	level_deaths += 1
	total_deaths += 1


func read_sign(id):
	signs_read[id] = true
	if signs_read.size() >= 12:
		unlock_achievement("lore")


func set_objective(text):
	emit_signal("objective_changed", text)


func collect_shard(id):
	if not id in shards:
		shards.append(id)
	emit_signal("shards_changed", shards.size())
	if shards.size() >= 3:
		unlock_achievement("shard_seeker")
	save_game()


func boss_beaten():
	boss_defeated = true
	if boss_damage_taken == 0:
		unlock_achievement("untouchable")


# Returns a dictionary with the level summary and awards stars/achievements.
func complete_level():
	timer_running = false
	var lvl = level_data()
	var stars = 1
	var all_sparks = level_sparks >= level_sparks_total and level_sparks_total > 0
	if level_sparks >= int(ceil(level_sparks_total * 0.75)):
		stars += 1
	if level_deaths == 0 or level_time <= lvl["par_time"]:
		stars += 1
	if all_sparks:
		unlock_achievement("collector")
	if level_deaths == 0:
		unlock_achievement("iron_will")
	if level_time <= lvl["par_time"]:
		unlock_achievement("swift")
	if stars >= 3:
		unlock_achievement("three_star")
	if current_level == 0:
		unlock_achievement("apprentice")
	if current_level == LEVELS.size() - 1:
		unlock_achievement("forged")
		game_completed = true
	best_stars[current_level] = max(best_stars[current_level], stars)
	if best_times[current_level] == 0 or level_time < best_times[current_level]:
		best_times[current_level] = int(level_time)
	unlocked_level = max(unlocked_level, min(current_level + 1, LEVELS.size() - 1))
	last_level_result = {
		"level": current_level, "time": level_time, "sparks": level_sparks, "sparks_total": level_sparks_total,
		"kills": level_kills, "deaths": level_deaths, "stars": stars, "par": lvl["par_time"],
		"achievements": new_achievements.duplicate()
	}
	save_game()
	return last_level_result


func total_stars():
	var t = 0
	for s in best_stars:
		t += s
	return t


# ---------------------------------------------------------------- achievements
func unlock_achievement(id):
	if achievements.has(id):
		return
	achievements[id] = true
	new_achievements.append(id)
	emit_signal("achievement_unlocked", id)
	save_game()


func achievement_info(id):
	for a in ACHIEVEMENTS:
		if a["id"] == id:
			return a
	return {"id": id, "title": id, "desc": ""}


# ---------------------------------------------------------------- settings
func apply_settings():
	var m = AudioServer.get_bus_index("Music")
	var s = AudioServer.get_bus_index("SFX")
	if m >= 0:
		AudioServer.set_bus_volume_db(m, linear2db(max(0.0001, settings["music"])))
	if s >= 0:
		AudioServer.set_bus_volume_db(s, linear2db(max(0.0001, settings["sfx"])))
	OS.window_fullscreen = settings["fullscreen"]


# ---------------------------------------------------------------- save / load
func save_game():
	var cf = ConfigFile.new()
	cf.set_value("progress", "unlocked_level", unlocked_level)
	cf.set_value("progress", "shards", shards)
	cf.set_value("progress", "abilities", abilities)
	cf.set_value("progress", "achievements", achievements)
	cf.set_value("progress", "best_stars", best_stars)
	cf.set_value("progress", "best_times", best_times)
	cf.set_value("progress", "game_completed", game_completed)
	cf.set_value("progress", "intro_seen", intro_seen)
	cf.set_value("stats", "total_sparks", total_sparks)
	cf.set_value("stats", "total_kills", total_kills)
	cf.set_value("stats", "total_deaths", total_deaths)
	cf.set_value("stats", "signs_read", signs_read)
	cf.set_value("stats", "play_time", play_time)
	cf.set_value("settings", "values", settings)
	cf.save(SAVE_PATH)


func load_game():
	var cf = ConfigFile.new()
	if cf.load(SAVE_PATH) != OK:
		return
	unlocked_level = cf.get_value("progress", "unlocked_level", 0)
	shards = cf.get_value("progress", "shards", [])
	abilities = cf.get_value("progress", "abilities", ["hammer"])
	achievements = cf.get_value("progress", "achievements", {})
	best_stars = cf.get_value("progress", "best_stars", [0, 0, 0, 0, 0, 0])
	best_times = cf.get_value("progress", "best_times", [0, 0, 0, 0, 0, 0])
	game_completed = cf.get_value("progress", "game_completed", false)
	intro_seen = cf.get_value("progress", "intro_seen", false)
	total_sparks = cf.get_value("stats", "total_sparks", 0)
	total_kills = cf.get_value("stats", "total_kills", 0)
	total_deaths = cf.get_value("stats", "total_deaths", 0)
	signs_read = cf.get_value("stats", "signs_read", {})
	play_time = cf.get_value("stats", "play_time", 0.0)
	var st = cf.get_value("settings", "values", settings)
	for k in st.keys():
		settings[k] = st[k]


func has_progress():
	return unlocked_level > 0 or shards.size() > 0 or best_stars[0] > 0


func format_time(t):
	t = int(t)
	return "%02d:%02d" % [t / 60, t % 60]
