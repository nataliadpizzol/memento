extends Sprite2D

var destination
@export var imgs:Array[String]

signal finished_animation()

const SHOWN_SCALE = 0.3
const RAYS = 10
var rays = Node2D.new()

func _ready():
	self.z_index = 1
	texture=load(imgs[GameManager.currentLevelNumber])
	scale=Vector2(0.045,0.045) # about the size of the pickup it replaces

	# Light rays fanning out behind the photo, fading towards their tips
	var reach=texture.get_size().length()*0.8
	for i in RAYS:
		var ray=Polygon2D.new()
		ray.polygon=PackedVector2Array([Vector2.ZERO,Vector2(reach,-reach*0.12),Vector2(reach,reach*0.12)])
		ray.vertex_colors=PackedColorArray([Color.WHITE,Color(1,1,1,0),Color(1,1,1,0)])
		ray.rotation=TAU*i/RAYS
		rays.add_child(ray)
	rays.show_behind_parent=true
	rays.modulate=Color(1,0.9,0.5,0)
	add_child(rays)

	var sparks=Utils.sparkles(130,40)
	sparks.scale=Vector2.ONE/SHOWN_SCALE # world-sized specks once the photo is fully grown
	add_child(sparks)

	# Spin up to the middle of the screen, overshooting a little, then the rays fade in
	var tween=create_tween().set_parallel().set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tween.tween_property(self,"position",destination,0.9)
	tween.tween_property(self,"scale",Vector2(SHOWN_SCALE,SHOWN_SCALE),0.9)
	tween.tween_property(self,"rotation",TAU,0.9).set_trans(Tween.TRANS_CUBIC)
	tween.tween_property(rays,"modulate:a",0.75,0.5).set_delay(0.6)
	await tween.finished

	var float_tween=create_tween().set_loops().set_trans(Tween.TRANS_SINE)
	float_tween.tween_property(self,"position:y",destination.y-6,0.6)
	float_tween.tween_property(self,"position:y",destination.y,0.6)
	await get_tree().create_timer(2.0).timeout
	finished_animation.emit()

func _process(delta):
	rays.rotation+=delta*0.7
