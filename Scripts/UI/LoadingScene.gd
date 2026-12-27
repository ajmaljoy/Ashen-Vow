extends Control
# ---------------------------------------------------------------------------
# Loading Scene - loads the next scene in the background with
# ResourceLoader.load_interactive() while Kael hammers at the anvil.
# Shows real progress, the destination and a rotating gameplay tip.
# ---------------------------------------------------------------------------

const TIPS = [
	"Dashing makes you invulnerable for a moment - dash THROUGH danger.",
	"Wardens always wind up before they strike. Watch for the glow.",
	"Light a forge brazier to save your progress and refill your hearts.",
	"Collect 75% of a level's sparks to earn a second star.",
	"Shield-Bearers block attacks from the front. Hit them from behind - or break the shield.",
	"Hold Space while falling to glide once you master the Wind Gust.",
	"Press Tab to open your Inventory and check your fragments.",
	"Falling into a pit costs one heart and returns you to the last safe ledge.",
	"Fire Strike burns straight through enemy projectiles.",
]

var _loader = null
var _target = ""
var _elapsed = 0.0
var _progress = 0.0
var _done = false
var _res = null

onready var bar = $Center/Bar
onready var label = $Center/Title
onready var tip = $Tip
onready var pct = $Center/Percent


func _ready():
	randomize()
	_target = SceneManager.target_scene
	if _target == "":
		# Game boot: first launch plays the Introduction, later launches go to the menu.
		_target = "res://Scenes/UI/IntroScene.tscn" if not GameState.intro_seen else "res://Scenes/UI/MainMenu.tscn"
		GameState.intro_next = "menu"
		label.text = "KINDLING THE FORGE..."
	else:
		label.text = SceneManager.target_title
	SceneManager.target_scene = ""
	tip.text = "TIP: " + TIPS[randi() % TIPS.size()]
	_loader = ResourceLoader.load_interactive(_target)
	$Anvil/Kael.play("attack")


func _process(delta):
	_elapsed += delta
	# Hammer strike loop with sparks
	if $Anvil/Kael.frame == 2 and not $Anvil/Sparks.emitting:
		$Anvil/Sparks.restart()
		$Anvil/Sparks.emitting = true
	if _loader and not _done:
		var err = _loader.poll()
		if err == ERR_FILE_EOF:
			_res = _loader.get_resource()
			_loader = null
			_done = true
		elif err == OK:
			_progress = float(_loader.get_stage()) / max(1, _loader.get_stage_count())
		else:
			push_error("Could not load " + _target)
			_loader = null
			_done = true
	var shown = min(1.0 if _done else _progress, _elapsed / 1.6)
	bar.value = lerp(bar.value, shown * 100.0, 0.25)
	pct.text = "%d%%" % int(bar.value)
	if _done and _elapsed > 1.7:
		set_process(false)
		bar.value = 100
		if _res:
			SceneManager.change_scene(_res, 0.3)
		else:
			SceneManager.change_scene(_target, 0.3)


func _on_kael_animation_finished():
	$Anvil/Kael.frame = 0
	$Anvil/Kael.play("attack")
