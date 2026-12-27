extends KinematicBody2D
# Platform that travels back and forth (timing challenge).

export var travel = Vector2(64, 0)
export var period = 4.0
var _origin = Vector2.ZERO
var _t = 0.0


func _ready():
	_origin = position
	_t = randf() * period * 0.25


func _physics_process(delta):
	_t += delta
	var k = (sin(_t / period * TAU) + 1.0) * 0.5
	position = _origin + travel * k
