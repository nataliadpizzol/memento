extends Node2D





func _ready():
	$CenterContainer2/VBoxContainer/Retry.grab_focus()

func _on_retry_pressed():
	GameManager.retrying=true
	get_tree().change_scene_to_file(GameManager.currentLevel)

	


func _on_menu_pressed():
	get_tree().change_scene_to_file("res://ui/main.tscn")
