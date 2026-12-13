extends StaticBody2D
@onready var sprite =$Sprite2D

# The platform's look in each themed level, by level number; other levels keep the scene's own (forest).
# All share the same gold frame (BG/make_platforms.py) so it always reads as "the thing Otto places".
const LOOKS={1:"res://themes/beach/platform.png",2:"res://themes/fair/platform.png",3:"res://themes/hollow/platform.png",4:"res://themes/station/platform.png",5:"res://themes/windmill/platform.png",6:"res://themes/chapel/platform.png",7:"res://themes/cabin/platform.png",8:"res://themes/home/platform.png",9:"res://themes/birth/platform.png",10:"res://themes/anniversary/platform.png",11:"res://themes/hospital/platform.png"}

func _ready():
	var full=sprite.scale
	if LOOKS.has(GameManager.currentLevelNumber):
		sprite.texture=load(LOOKS[GameManager.currentLevelNumber])
	sprite.scale=full/4 # pops in, growing to full size
	create_tween().tween_property(sprite,"scale",full,0.5)
