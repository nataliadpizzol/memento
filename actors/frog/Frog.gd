extends CharacterBody2D

@export var speed = 250
@export var acceleration = 0.5
@export var gravity = 4000
 
var chase = false
@export var sheet: Texture2D # a level's own creature (e.g. bats), laid out like the ghost sheet; empty = ghost

@onready var player = get_node("../Player/Player")
@onready var animated_sprite = get_node("AnimatedSprite2D")
@onready var raycast = $RayCast2D
@onready var home = position

func _ready():
	if sheet:
		var frames=animated_sprite.sprite_frames.duplicate()
		for anim in ["Idle","Jump"]: # Death keeps the shared puff
			for i in frames.get_frame_count(anim):
				var frame=frames.get_frame_texture(anim,i).duplicate()
				frame.atlas=sheet
				frames.set_frame(anim,i,frame,frames.get_frame_duration(anim,i))
		animated_sprite.sprite_frames=frames
	animated_sprite.play("Idle")

# Called every frame. 'delta' is the elapsed time since the previous frame.
func _physics_process(delta):
	var blend
	if player.respawning: # back home while the player comes back, so it can't sit on their path or chase them there
		position=home
		velocity=Vector2.ZERO
		chase=false # the detection area sets it again if the player comes back within reach
		return
	if animated_sprite.animation != "Death":
		
		if chase: 
			var direction = (player.position - self.position).normalized()
			raycast.target_position = direction *150 # Sets the ray direction
			raycast.force_raycast_update()
			if raycast.is_colliding() and raycast.get_collider().is_in_group("player"):
				
				animated_sprite.play("Jump")
				blend =  1 - pow(0.5 , delta * acceleration *15)
				velocity=lerp(velocity,direction*speed,blend)
				if direction.x > 0:
					animated_sprite.flip_h = true
				else:
					animated_sprite.flip_h = false
			else:
				
				animated_sprite.play("Idle")
				velocity=Vector2.ZERO
		else:
		
			animated_sprite.play("Idle")
			velocity=Vector2.ZERO
		move_and_slide()


func _on_player_detection_body_entered(body):
	if body.is_in_group("player"):
		chase = true
		
		
		
func _on_player_detection_body_exited(body):
	if body.is_in_group("player"):
		chase = false


func _on_player_death_body_entered(body):
	if body.is_in_group("player") and not body.respawning:
		if animated_sprite.animation != "Death":
			body.resetPos()
