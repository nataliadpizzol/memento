extends Node2D
# Shows a timed dialog when the level starts. Set the exports in the level scene.

@export var lines: Array[String] = []
@export var dialog_position := Vector2.ZERO
@export var duration := 5.0 # seconds before the line goes away

@onready var timer = $DialogTimer

func _ready():
	if GameManager.retrying: # skip the story line; never free this node, it is the level's root
		GameManager.retrying=false
		return
	GameManager.start_dialog(dialog_position, lines)
	timer.set_wait_time(duration)
	timer.start()


func _on_dialog_timer_timeout():
	GameManager.nextLine()
	timer.queue_free()
