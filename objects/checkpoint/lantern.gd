extends Area2D
# A checkpoint. Otto lights it by walking past, and every death sends him back to the last lantern he lit.
# The level's start has one lit from the beginning (Player.gd adds it).
# Place it roughly on the ground (a little above, or a little sunk in); it stands on the top of the ground there.

@export var lit=false

func _ready():
	$Sprite2D.frame=1 if lit else 0
	var player=get_tree().get_first_node_in_group("player")
	if player:
		Utils.standOnGround(self,player.tilemap)

func _on_body_entered(body):
	if not lit and body.is_in_group("player") and not body.respawning:
		light(true)
		body.checkpoint=self

func light(announce:bool):
	lit=true
	$Sprite2D.frame=1
	if announce:
		$Chime.play()
		var pop=create_tween()
		pop.tween_property($Sprite2D,"scale",Vector2(2.6,2.6),0.1)
		pop.tween_property($Sprite2D,"scale",Vector2(2,2),0.25)
