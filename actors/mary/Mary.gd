extends Sprite2D
# Mary, waiting well beyond the photo with her back to us: her face is the one thing Otto can't remember yet,
# and the photo always pulls him out of the memory before he reaches her.
# Place her roughly above the ground; she settles onto whatever is below her.

@export var face: Texture2D # last level only: she stands before the photo, and turns round when Otto reaches her

func _ready():
	set_process(face!=null)
	Utils.standOnGround(self,get_node("../Player/Player").tilemap)

func _process(_delta):
	var gap=get_node("../Player/Player").global_position-global_position
	if absf(gap.x)<26 and absf(gap.y)<70: # Otto is touching her
		set_process(false)
		var full=scale.x
		var turn=create_tween()
		turn.tween_property(self,"scale:x",0.0,0.25)
		turn.tween_callback(func(): texture=face)
		turn.tween_property(self,"scale:x",full,0.25)
