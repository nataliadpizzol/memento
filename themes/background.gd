extends ParallaxBackground

# A background picture is a loop of frames stacked top to bottom, each FRAME_H px tall (BG/pixelcore/project/build.mjs).
const FRAME_H = 324
const FPS = 6.0 # held steps, like the rest of the pixel art

var scroll_speed = 100
var clock = 0.0
var sheets: Array[Sprite2D] = []


func _ready():
	for sprite in find_children("*", "Sprite2D", true, false):
		if sprite.texture and sprite.texture.get_height() > FRAME_H:
			sprite.vframes = sprite.texture.get_height() / FRAME_H
			sheets.append(sprite)


func _process(delta):
	scroll_offset.x -= scroll_speed * delta
	clock += delta
	for sprite in sheets:
		sprite.frame = int(clock * FPS) % sprite.vframes
