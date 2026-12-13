extends Node2D

@export var size = 10.0

@export var speed = 0.1

@export var texture: Texture2D # a level's own look for the bar (e.g. a clock hand); empty = spikes

@onready var spike=$Spikes
@onready var sprite=$Spikes/Sprite2D
@onready var col1=$Spikes/Area2D/CollisionShape2D
@onready var col2=$Spikes/CollisionShape2D
@onready var area=$Area2D

var base_speed

func _ready():
	base_speed=speed
	sprite.scale=Vector2(98,9)/sprite.texture.get_size()*size # 98x9 px per unit of size, whatever look the level gave the spikes
	Utils.reskin(sprite,texture)
	col1.scale=Vector2(size*1.02,size/1.98)
	col2.scale=Vector2(size,size/2)
	area.scale=Vector2(size,size/2)
# Called every frame. 'delta' is the elapsed time since the previous frame.
func _process(delta):
	if speed==0 and not _blocked():
		speed=base_speed # the blocker (e.g. a log) was blown up
	# speed is in radians per frame at 60 FPS, kept so values set in the level scenes still match.
	rotation+=speed*60.0*delta


func _is_blocker(body):
	return not body.is_in_group("spike") and not body.is_in_group("player")

func _blocked():
	return area.get_overlapping_bodies().any(func(b): return _is_blocker(b) and not b.is_queued_for_deletion())

func _on_area_2d_body_entered(body):
	if _is_blocker(body):
		speed=0
		
