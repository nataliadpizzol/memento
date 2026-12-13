extends StaticBody2D

@onready var anim = get_node("AnimationPlayer")

func _ready():
	anim.play("explosion")
	await anim.animation_finished
	queue_free()


func clearTiles(tilemap: TileMap):
	var cell_pos = tilemap.local_to_map(tilemap.to_local(global_position))
	var radius = 4
	for x in range(-radius, radius + 1):
		for y in range(-radius, radius + 1):
			var offset = Vector2i(x, y)
			if Vector2(offset).length() <= radius:
				tilemap.set_cell(0, cell_pos + offset, -1)


func setDestroy(body):
		if body.is_in_group("destroy"):
			if body is TileMap:
				clearTiles(body)
			else:
				body.queue_free()
	



func _on_center_body_entered(body):
	setDestroy(body)


