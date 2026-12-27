extends KinematicBody2D
# Cracked stone wall - only Shield Break shatters it (ability gate).

var broken = false


func _ready():
	add_to_group("breakable")
	if GameState.is_collected(str(get_path())):
		queue_free()


func take_hit(dmg, from, kind):
	if broken:
		return false
	if kind != "smash":
		AudioManager.play_sfx("shield_block", 0.1, -4)
		var hud = get_tree().get_nodes_in_group("hud")
		if hud.size() and GameState.has_ability("shieldbreak"):
			hud[0].show_message("CRACKED STONE - USE SHIELD BREAK (Q)")
		elif hud.size():
			hud[0].show_message("THIS STONE IS TOO STRONG... FOR NOW")
		return false
	smash()
	return true


func smash():
	if broken:
		return
	broken = true
	GameState.mark_collected(str(get_path()))
	AudioManager.play_sfx("break")
	get_tree().call_group("camera", "shake", 4.0, 0.25)
	$Particles.emitting = true
	$Sprite.visible = false
	$CollisionShape2D.set_deferred("disabled", true)
	yield(get_tree().create_timer(1.0), "timeout")
	queue_free()
