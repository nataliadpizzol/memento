extends Node

@onready var text_box_scene=preload("res://ui/text_box.tscn")

var dialog_lines: Array[String] = []
var current_line_index=0

var text_box
var text_box_position

var is_dialog_active=false
var can_advance_line=false
var enter_advances=true # false: the caller advances lines itself (tutorial)

var currentLevel:String
var currentLevelNumber:int
var nextLevel:String
var pendingState:Dictionary={} # mid-level state of the save being loaded; the level's Player consumes it
var pauseScreenshot:Image # the game as it looked when the pause menu opened, for the save thumbnail
var currentSaveId:int=-1 # save slot this playthrough was loaded from or last saved to; -1 = not saved yet
var lastStars:int=0 # rating of the level just cleared; 0 = untimed (tutorial)
var lastTimeLeft:float=0.0
var skipTutorial:=false # chosen at New Game: the intro leads straight to the first level
var retrying:=false # set by Retry/Replay; the level's story dialog skips itself once
var lastTime:float=0.0 # seconds the level just cleared took (0 = untimed)

# Chosen at New Game and kept with each save. time_scale stretches every level's clock; 0 means no clock at all.
const DIFFICULTIES = {
	"story": {"name": "Story", "time_scale": 0.0, "about": "No clock. Take your time with each memory."},
	"relaxed": {"name": "Relaxed", "time_scale": 1.5, "about": "A clock with 50% more time. Earn up to 3 stars."},
	"speedrun": {"name": "Speedrun", "time_scale": 1.0, "about": "The tightest clock, to the hundredth. Beat your fastest times."},
}
const DEFAULT_DIFFICULTY = "relaxed"
var difficulty:String=DEFAULT_DIFFICULTY

# A level's clock in seconds for the current difficulty (0 = untimed).
func levelTime(base:float) -> float:
	return base*DIFFICULTIES[difficulty]["time_scale"]

func difficultyName() -> String:
	return DIFFICULTIES[difficulty]["name"]

# A story line the player has to read: Otto, the clock and anything that fires at him wait for it.
# The tutorial's hints (Enter doesn't advance them) ask you to move, so they don't count.
func is_reading() -> bool:
	return is_dialog_active and enter_advances

func start_dialog(position:Vector2, lines:Array[String], enter_advances_lines:=true, start_index:=0):
	if is_dialog_active:
		return
	
	enter_advances=enter_advances_lines
	dialog_lines=lines
	text_box_position=position
	current_line_index=clampi(start_index,0,lines.size()-1)
	
	show_text_box()
	is_dialog_active=true
	

func show_text_box():
	text_box=text_box_scene.instantiate()
	text_box.finished_displaying.connect(_on_text_box_finished_displaying)
	get_tree().root.add_child(text_box)
	text_box.global_position=text_box_position
	text_box.display_text(dialog_lines[current_line_index])
	can_advance_line=false
	
func _on_text_box_finished_displaying():
	can_advance_line=true
	
func _unhandled_input(event):

	var clicked = event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT
	if(
		(event.is_action_pressed("Enter") or clicked) &&
		is_dialog_active &&
		enter_advances &&
		can_advance_line
	):
		nextLine()

func nextLine():
	if not is_dialog_active:
		return
	if is_instance_valid(text_box):
		text_box.queue_free()
	
	current_line_index+=1
		
	if current_line_index >= dialog_lines.size():
		is_dialog_active=false
		current_line_index=0
		return
	show_text_box()
	
	
	
func end_dialog():
	if is_instance_valid(text_box):
		text_box.queue_free()
	is_dialog_active=false
	current_line_index=0
