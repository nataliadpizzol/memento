extends RigidBody2D



@export var speed = 250
@export var angle=0
var texture: Texture2D # set by the shooter: a level's own projectile, drawn pointing right
var direction =Vector2.ZERO

func _ready():
	set_gravity_scale(0)
	if texture:
		Utils.reskin($Sprite2D,texture)
		rotation=angle # point the way it flies
		lock_rotation=true
	direction= Vector2.RIGHT.rotated(angle)


func _physics_process(delta):
# Multiply by the desired speed
	var velocity = direction * speed
# Apply the velocity to the RigidBody2D
	set_linear_velocity(velocity)


func _on_area_2d_body_entered(body):
	if body.is_in_group("player") and not body.respawning:
		queue_free()
		body.resetPos()
	elif body is TileMap or body.is_in_group("destroy") or body.is_in_group("shotDestroy"):
		queue_free()
