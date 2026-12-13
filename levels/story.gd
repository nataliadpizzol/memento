extends Node2D


const lines:Array[String] = ["Beep... beep... beep.",
							"That's a machine. Not the forest. Not home.",
							"My name is... Otto. Yes. Otto.",
							"The last thing I remember is a white ceiling. A hospital.",
							"But there's someone I'm meant to find. Mary.",
							"Mary! ...Why can't I see her face?",
							"I remember her laugh. Almost. Like a song fading out.",
							"If I hold on to my memories, maybe I can find her. Before they slip away."
							]

@onready var transition_node= $Transition

var start_transition=false
var reading_line=-1 # the line whose reading time is being counted
var read_for=0.0
var room_clock=0.0 # the room picture is a loop of frames, played at 6 a second like the level backgrounds


func _ready():
	transition_node.visible=false
	GameManager.start_dialog(Vector2(380,360),lines)

	
func _skip():
	$Skip.hide()
	GameManager.end_dialog()


func _process(delta):
	room_clock+=delta
	$Sprite2D.frame=int(room_clock*6.0)%$Sprite2D.vframes

	if start_transition:
		return

	if Input.is_action_just_pressed("pause"):
		_skip()

	# Each line moves on by itself once typed out and given time to be read; Enter still skips ahead.
	if GameManager.is_dialog_active and GameManager.can_advance_line:
		if reading_line!=GameManager.current_line_index:
			reading_line=GameManager.current_line_index
			read_for=0.0
		read_for+=delta
		if read_for>=1.5+0.04*lines[reading_line].length(): # longer lines stay up longer
			GameManager.nextLine()
		
	if not GameManager.is_dialog_active:
		start_transition=true
	
	if start_transition:
		await transition_node.play_in(2,0.7)
		get_tree().change_scene_to_file("res://levels/level_2.tscn" if GameManager.skipTutorial else "res://levels/tutorial.tscn")
