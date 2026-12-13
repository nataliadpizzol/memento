extends Control

const TUTORIAL="res://levels/tutorial.tscn"
const FIRST_LEVEL="res://levels/level_2.tscn"

signal finished_pausing()

func _ready():
	var resume=$CanvasLayer/CenterContainer2/VBoxContainer/Resume
	resume.grab_focus()
	resume.shortcut=Utils.backShortcut(["pause"]) # Escape or the pause key closes the menu
	$CanvasLayer/CenterContainer2/VBoxContainer/SkipTutorial.visible=GameManager.currentLevel==TUTORIAL

func _on_resume_pressed():
	finished_pausing.emit()
	self.queue_free()


# Asks for a name first; Cancel in that popup goes back to the pause menu without saving.
func _on_save_quit_pressed():
	Utils.askName($CanvasLayer,Utils.currentSaveName(),func(save_name):
		var player=get_tree().get_first_node_in_group("player")
		Utils.writeSave(GameManager.currentLevel,GameManager.currentLevelNumber,player.capture_state() if player else {},GameManager.pauseScreenshot)
		Utils.renameSave(GameManager.currentSaveId,save_name)
		_on_main_menu_pressed())


# Starts the current level over from its beginning, after a confirm (Enter cancels).
func _on_restart_pressed():
	var note=Utils.label("You'll lose your progress in this level.",16,Utils.MUTED)
	note.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	var cancel=Utils.popup($CanvasLayer,"Restart this level?",note,"Restart",func():
		GameManager.end_dialog() # a hint box left open would block input in the new run
		GameManager.retrying=true # skip the story line, as Retry does
		get_tree().paused=false
		get_tree().change_scene_to_file(GameManager.currentLevel))
	cancel.grab_focus()


func _on_skip_tutorial_pressed():
	GameManager.end_dialog()
	get_tree().paused=false
	get_tree().change_scene_to_file(FIRST_LEVEL)


func _on_settings_pressed():
	Settings.open($CanvasLayer)


func _on_quit_without_saving_pressed():
	var note=Utils.label("Your progress will be lost.",16,Utils.MUTED)
	note.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	var cancel=Utils.popup($CanvasLayer,"Exit without saving?",note,"Exit",_on_main_menu_pressed)
	cancel.grab_focus() # Enter cancels by default


func _on_main_menu_pressed():
	get_tree().paused=false
	get_tree().change_scene_to_file("res://ui/main.tscn")
	

