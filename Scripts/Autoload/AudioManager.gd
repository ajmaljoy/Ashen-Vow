extends Node
# ---------------------------------------------------------------------------
# AudioManager (autoload)
# Cross-fading music player plus a small pool of SFX players.
# All music and sound effects are original, generated for this project.
# ---------------------------------------------------------------------------

const MUSIC_DIR = "res://Assets/Audio/Music/"
const SFX_DIR = "res://Assets/Audio/SFX/"

var _music_a
var _music_b
var _active
var current_track = ""
var _sfx_pool = []
var _sfx_cache = {}


func _ready():
	pause_mode = Node.PAUSE_MODE_PROCESS
	_music_a = _make_music_player()
	_music_b = _make_music_player()
	_active = _music_a
	for i in range(10):
		var p = AudioStreamPlayer.new()
		p.bus = "SFX"
		add_child(p)
		_sfx_pool.append(p)


func _make_music_player():
	var p = AudioStreamPlayer.new()
	p.bus = "Music"
	p.volume_db = -80
	add_child(p)
	p.connect("finished", self, "_on_music_finished", [p])
	return p


func _on_music_finished(p):
	# Loop seamlessly even if the import loop flag is turned off.
	if p == _active and current_track != "":
		p.play()


func play_music(track, fade = 1.0):
	if track == current_track:
		return
	current_track = track
	var old = _active
	_active = _music_b if _active == _music_a else _music_a
	var stream = load(MUSIC_DIR + track + ".ogg")
	_active.stream = stream
	_active.volume_db = -40
	_active.play()
	var tw = create_tween().set_parallel(true)
	tw.tween_property(_active, "volume_db", 0.0, fade)
	if old.playing:
		tw.tween_property(old, "volume_db", -60.0, fade)
		tw.chain().tween_callback(old, "stop")


func stop_music(fade = 1.0):
	current_track = ""
	var tw = create_tween()
	tw.tween_property(_active, "volume_db", -60.0, fade)
	tw.tween_callback(_active, "stop")


func duck_music(amount_db = -10.0, time = 0.3):
	create_tween().tween_property(_active, "volume_db", amount_db, time)


func unduck_music(time = 0.5):
	create_tween().tween_property(_active, "volume_db", 0.0, time)


func play_sfx(name, pitch_variation = 0.0, volume_db = 0.0):
	if not _sfx_cache.has(name):
		var path = SFX_DIR + name + ".wav"
		if not ResourceLoader.exists(path):
			return
		_sfx_cache[name] = load(path)
	for p in _sfx_pool:
		if not p.playing:
			p.stream = _sfx_cache[name]
			p.pitch_scale = 1.0 + rand_range(-pitch_variation, pitch_variation)
			p.volume_db = volume_db
			p.play()
			return
	# All busy: steal the first player.
	_sfx_pool[0].stream = _sfx_cache[name]
	_sfx_pool[0].play()
