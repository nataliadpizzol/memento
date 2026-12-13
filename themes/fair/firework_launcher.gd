extends Timer
# Every timeout a firework flies in from beyond the right edge of the screen, aimed at Otto.
# Set wait_time in the level scene.

const FIREWORK = preload("res://themes/fair/firework.tscn")

@onready var player = get_node("../Player/Player")

func _ready():
	timeout.connect(_launch)
	start()

# The countdown waits while the story is on screen, so the first rocket comes a full wait_time after it closes.
func _process(_delta):
	paused = GameManager.is_reading()

func _launch():
	if player.respawning: # nothing waiting for Otto at the lantern
		return
	var rocket = FIREWORK.instantiate()
	rocket.target = player
	rocket.position = player.global_position + Vector2(560, randf_range(-140, 20))
	rocket.rotation = (player.global_position - rocket.position).angle()
	get_parent().add_child(rocket)
