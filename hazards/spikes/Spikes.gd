extends RigidBody2D

@export var move=true
@export var speed = 250
@export var angle=0
@export var texture: Texture2D # a level's own look (e.g. harrow teeth); empty = spikes
var direction =Vector2.ZERO
# The look of every spike in a level that has no texture of its own, keyed like platform.gd.
const LOOKS={7:"res://themes/cabin/spikes.png",9:"res://themes/birth/spikes.png",10:"res://themes/anniversary/spikes.png",11:"res://themes/hospital/spikes.png"}

func _ready():
	add_to_group("spike")
	if not texture and LOOKS.has(GameManager.currentLevelNumber):
		texture=load(LOOKS[GameManager.currentLevelNumber])
	Utils.reskin($Sprite2D,texture)
	set_gravity_scale(0)
	direction= Vector2.DOWN.rotated(angle)
	
	if move:
		$Sprite2D.modulate.g=0.4
		$Sprite2D.modulate.b=0.4
	else:
		freeze=true
	if GameManager.currentLevelNumber>5 and not texture: # a level's own look keeps its colours
		$Sprite2D.modulate = Color("#2059ff")

func _physics_process(delta):
	if move:
# Multiply by the desired speed
		var velocity = direction * speed
# Apply the velocity to the RigidBody2D
		set_linear_velocity(velocity)


func _on_area_2d_body_entered(body):
	
	if body.is_in_group("player") and not body.respawning:
		body.resetPos()
	else:
		
		if not body.is_in_group("spike") and move:
			await get_tree().create_timer(0.3).timeout
			queue_free()
