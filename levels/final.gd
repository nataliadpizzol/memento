extends Node2D


const lines:Array[String] = ["There you are, Mary. I can see your face again.",
							"The beach. The fair. The snowball you never missed. Forty winters of you.",
							"You told me not to forget. I won't. Not ever again.",
							"Now I can go on in peace.",
							]

@onready var transition_node= $Transition

var started_dialog=false


func _ready():
	await transition_node.play_out(2,1.0)
	GameManager.start_dialog(Vector2(180,570),lines) # sits between the photo and the button
	started_dialog=true


func _process(_delta):
	if started_dialog and not GameManager.is_dialog_active and not $Menu.visible:
		$Menu.show()
		$Menu.grab_focus()


func _on_menu_pressed():
	$Menu.disabled=true
	await transition_node.play_in(2,0.7)
	get_tree().change_scene_to_file("res://ui/main.tscn")
