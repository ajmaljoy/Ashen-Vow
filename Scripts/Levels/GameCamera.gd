extends Camera2D
# ---------------------------------------------------------------------------
# Cinematic follow camera: smoothed follow with look-ahead, screen shake and
# scripted pans (used for boss introductions).
# ---------------------------------------------------------------------------

var target = null
var focus_point = null       # Vector2 while a cinematic pan is active
var _shake = 0.0
var _shake_t = 0.0
var _look = 0.0


func _ready():
	add_to_group("camera")
	current = true


func _physics_process(delta):
	var goal = global_position
	if focus_point != null:
		goal = focus_point
	elif target and is_instance_valid(target):
		var f = target.facing if "facing" in target else 1
		_look = lerp(_look, f * 36.0, delta * 2.0)
		goal = target.global_position + Vector2(_look, -28)
	global_position = global_position.linear_interpolate(goal, clamp(delta * 6.0, 0, 1))
	if _shake_t > 0:
		_shake_t -= delta
		offset = Vector2(rand_range(-_shake, _shake), rand_range(-_shake, _shake))
		_shake = lerp(_shake, 0, delta * 4)
	else:
		offset = Vector2.ZERO


func snap_to_target():
	if target:
		global_position = target.global_position + Vector2(0, -28)
		reset_smoothing()


func shake(amount, duration):
	_shake = max(_shake, amount)
	_shake_t = max(_shake_t, duration)


func pan_to(point):
	focus_point = point


func release():
	focus_point = null


func set_limits(rect):
	limit_left = int(rect.position.x)
	limit_top = int(rect.position.y)
	limit_right = int(rect.end.x)
	limit_bottom = int(rect.end.y)
