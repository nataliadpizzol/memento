extends CanvasLayer

# Covers the screen. Awaitable: returns when the animation ends (screen stays covered).
func play_in(type = 2, speed = 0.7, player = 0):
	await _play("transition_in", type, speed, player)

# Reveals the screen. Awaitable: hides itself when the animation ends.
func play_out(type = 2, speed = 1.0, player = 0):
	await _play("transition_out", type, speed, player)
	visible = false

# Child nodes are looked up here, not with @onready: callers (e.g. Player._ready)
# can run before this node's own _ready.
func _play(anim_name: String, type, speed, player):
	var fill = $Fill
	var anim = $Fill/Animation
	visible = true
	fill.material.set_shader_parameter("type", type)
	anim.speed_scale = speed
	if type == 1:
		fill.material.set_shader_parameter("player", player)
	anim.play(anim_name)
	await anim.animation_finished
