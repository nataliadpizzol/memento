extends StaticBody2D

@export var delay=3.0 # seconds between shots; delay*shot_speed is the gap between shots in flight
@export var shot_speed=150.0 # pixels per second
@onready var timer=$Timer

@onready var player = get_node("../Player/Player")

@onready var shot=preload("res://hazards/shots/shot_kill.tscn")

@export var shot_node: Node2D
@export var texture: Texture2D # a level's own look (e.g. a nail gun); empty = snow cannon
@export var shot_texture: Texture2D # and what it fires; empty = snowball

@onready var visibility_notifier = $VisibleOnScreenNotifier2D

func _ready():
	Utils.reskin($Sprite2D,texture)
	timer.wait_time=delay
	timer.start()

func _process(_delta):
	timer.paused=GameManager.is_reading() # nothing fires during the story; the countdown resumes after it
	self.look_at(player.global_position)
	$Sprite2D.flip_v=absf(wrapf(rotation,-PI,PI))>PI/2 # keep a hand tool the right way up when it aims left

func _on_timer_timeout():
	if visibility_notifier.is_on_screen() and not player.respawning: # no shots waiting at the respawn spot
		var shot_instance=shot.instantiate()
		shot_instance.angle=rotation
		shot_instance.speed=shot_speed
		shot_instance.texture=shot_texture
		shot_instance.position=position+Vector2.RIGHT.rotated(rotation)*38
		shot_node.add_child(shot_instance)
	timer.start()
