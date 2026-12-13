extends StaticBody2D

enum EnumState {PRE, FALL}
var state= EnumState.PRE
var spike_scene = preload("res://hazards/spikes/spikes.tscn")
@onready var sprite = $Sprite2D
@export var wait = 3.0
@export var delay=3.0
var counter=0
var spike_instance
@onready var collider =get_node("CollisionShape2D")
@export var spike_speed=250
@export var texture: Texture2D # a level's own look for what falls (e.g. luggage); empty = spikes

func _ready():
	Utils.reskin(sprite,texture)

func _physics_process(delta):
	if state == EnumState.PRE:
		if counter >= wait:
			state =EnumState.FALL
			counter= 0
			spike_instance = spike_scene.instantiate()
			spike_instance.angle= rotation
			spike_instance.speed=spike_speed
			add_child(spike_instance)
			if texture:
				Utils.reskin(spike_instance.get_node("Sprite2D"),texture)
				spike_instance.get_node("Sprite2D").modulate=Color.WHITE # keep its own colours; spikes fall red
			sprite.visible=false
			sprite.modulate.g=1.0
			sprite.modulate.b=1.0
			collider.disabled=true
		elif counter == 0:
			var tween = create_tween().set_parallel()
			tween.tween_property(sprite,"modulate:g", 0.4,wait)
			tween.tween_property(sprite,"modulate:b", 0.4,wait)
		counter +=delta
	else:
		if state == EnumState.FALL:
			counter+=delta
			if counter >= delay:
				state=EnumState.PRE
				sprite.modulate.g=1
				sprite.modulate.b=1
				sprite.visible=true
				collider.disabled=false
				counter=0


func _on_area_2d_body_entered(body):
	if body.is_in_group("player") and sprite.visible:
		body.resetPos()
