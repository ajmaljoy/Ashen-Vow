extends Area2D
# Generic player zone: water (swim), vine (climb) or updraft (wind gust).

export(String, "water", "vine", "updraft") var kind = "water"


func _ready():
	connect("body_entered", self, "_on_enter")
	connect("body_exited", self, "_on_exit")


func _on_enter(b):
	if not b.is_in_group("player"):
		return
	match kind:
		"water":
			b.water_count += 1
		"vine":
			b.vine_count += 1
		"updraft":
			b.updraft_count += 1


func _on_exit(b):
	if not b.is_in_group("player"):
		return
	match kind:
		"water":
			b.water_count = max(0, b.water_count - 1)
		"vine":
			b.vine_count = max(0, b.vine_count - 1)
		"updraft":
			b.updraft_count = max(0, b.updraft_count - 1)
