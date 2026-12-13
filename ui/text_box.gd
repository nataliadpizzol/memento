extends MarginContainer


@onready var label = $MarginContainer/Label
@onready var timer = $LetterDisplayTimer

const MAX_WIDTH = 560

var text =""
var letter_index=0
var letter_time=0.03
var space_time=0.06
var punctuation_time=0.2

signal finished_displaying()

func display_text(text_to_display: String):
	text=text_to_display
	label.text=text_to_display
	label.autowrap_mode=TextServer.AUTOWRAP_OFF
	modulate.a=0.0 # stay invisible until size and position are final (no visible jump)

	# One-line width of the whole box; wrap only when it would be wider than MAX_WIDTH.
	var full_width=$MarginContainer.get_combined_minimum_size().x
	custom_minimum_size.x=min(full_width,MAX_WIDTH)
	if full_width>MAX_WIDTH:
		label.autowrap_mode=TextServer.AUTOWRAP_WORD
		# Explicit wrap width, so the label's wrapped height is known right away.
		var side_margins=$MarginContainer.get_theme_constant("margin_left")+$MarginContainer.get_theme_constant("margin_right")
		label.custom_minimum_size.x=MAX_WIDTH-side_margins
	reset_size()
	await get_tree().process_frame
	await get_tree().process_frame
	reset_size()
	custom_minimum_size.y=size.y # keep the final height while letters appear

	# Always centered horizontally on screen; the caller's y is where the box sits above.
	var screen=get_viewport().get_visible_rect().size
	global_position.x=(screen.x-size.x)/2
	global_position.y=maxf(8.0,global_position.y-size.y-24)
	# The box lives in world space, so in a level that starts far from the origin that spot is off camera: bring it into view.
	var view=get_viewport().get_canvas_transform().affine_inverse()*get_viewport().get_visible_rect()
	if not view.encloses(get_global_rect()):
		global_position.x=view.position.x+(view.size.x-size.x)/2
		global_position.y=clampf(global_position.y,view.position.y+8,view.end.y-size.y-8)

	label.text=""
	_avoid_player(1.0) # start clear of the player, so the box never pops in over them
	_pop_in()
	display_letter()


# Short entrance: fades in while sliding up 12px. No scaling, which shimmers on pixel fonts.
func _pop_in():
	var end_y=position.y
	position.y=end_y+12
	var tween=create_tween().set_parallel()
	tween.tween_property(self,"position:y",end_y,0.22).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tween.tween_property(self,"modulate:a",1.0,0.18)
	tween.finished.connect(func(): settled=true)


var settled=false # true once the entrance is over; until then the tween owns the position

# The player keeps moving (tutorial) and the camera follows them, so keep checking.
func _process(delta):
	if settled:
		_avoid_player(minf(1.0,delta*12))

# If the box covers the player, glide it just above their head, or just below their feet when there's no room above.
# weight 1 snaps there.
func _avoid_player(weight:float):
	var player=get_tree().get_first_node_in_group("player")
	if player==null: # story screens have no player
		return
	var body=Rect2(player.global_position-Vector2(40,60),Vector2(80,104)) # the sprite plus a little room; origin is ~32 above the feet
	if not get_global_rect().intersects(body):
		return
	var view=get_viewport().get_canvas_transform().affine_inverse()*get_viewport().get_visible_rect()
	var above=body.position.y-size.y-8
	var target=above if above>=view.position.y+8 else body.end.y+8
	global_position.y=lerpf(global_position.y,target,weight)


func display_letter():
	label.text+=text[letter_index]
	letter_index+=1
	if letter_index>=text.length():
		finished_displaying.emit()
		return
	
	match text[letter_index]:
		"!",",",".","?":
			timer.start(punctuation_time*Settings.textSpeed())
		" ":
			timer.start(space_time*Settings.textSpeed())
		_:
			timer.start(letter_time*Settings.textSpeed())
	


func _on_letter_display_timer_timeout():
	
	display_letter()
 
