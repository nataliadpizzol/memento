extends Area2D

var variation=12
var initial_pos
var offset=0
var up=true

func _ready():
	initial_pos=position
	add_child(Utils.sparkles(20,16))
	var sprite=$AnimatedSprite2D
	var shimmer=create_tween().set_loops().set_trans(Tween.TRANS_SINE)
	shimmer.tween_property(sprite,"scale",sprite.scale*1.15,0.5)
	shimmer.tween_property(sprite,"scale",sprite.scale,0.5)

func _on_body_entered(body):
	if body.is_in_group("player"):
		body.rewardpos=position # the reveal starts where the photo is now, not where it started bobbing
		body.nextLevelBool=true
		body.loading_next=true
		queue_free()

const BOB_SPEED = 18.0 # pixels per second (was 0.3 per frame at 60 FPS)

func _process(delta):
	var step = BOB_SPEED * delta
	if up:
		offset+=step
		position.y+=step
		if offset>=variation:
			up=not up
	else:
		offset-=step
		position.y-=step
		if offset<=-variation:
			up=not up
