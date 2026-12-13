extends Node2D

const TRASH_ICON = preload("res://assets/icons/trash.png")
const PENCIL_ICON = preload("res://assets/icons/pencil.png")

@onready var box = $CenterContainer/VBoxContainer
@onready var play_button = $CenterContainer/VBoxContainer/Play
@onready var load_button = $CenterContainer/VBoxContainer/Load
@onready var quit_button = $CenterContainer/VBoxContainer/Quit
var saves_view:Array[Control] = [] # the saved-games list and its Back button, while open

func _ready():
	GameManager.currentSaveId=-1 # back on the menu: no playthrough is active
	GameManager.pendingState={}
	_show_saves(false)

func _on_quit_pressed():
	get_tree().quit()


# New Game first asks for a difficulty: one toggle per mode, with what it means beside it.
func _on_play_pressed():
	var choices=VBoxContainer.new()
	choices.add_theme_constant_override("separation",12)
	var group=ButtonGroup.new()
	var chosen=null
	for id in GameManager.DIFFICULTIES:
		var mode=GameManager.DIFFICULTIES[id]
		var row=HBoxContainer.new()
		row.add_theme_constant_override("separation",16)
		var button=_button(mode["name"],180)
		button.toggle_mode=true
		button.button_group=group
		button.set_meta("difficulty",id)
		row.add_child(button)
		var about=Utils.label(mode["about"],14,Utils.MUTED)
		about.custom_minimum_size.x=330
		about.autowrap_mode=TextServer.AUTOWRAP_WORD
		about.size_flags_vertical=Control.SIZE_SHRINK_CENTER
		row.add_child(about)
		choices.add_child(row)
		if id==GameManager.difficulty:
			chosen=button
	chosen.button_pressed=true
	var skip=CheckBox.new()
	skip.text="Skip the tutorial"
	skip.button_pressed=GameManager.skipTutorial
	choices.add_child(skip)
	Utils.popup(self,"Choose a difficulty",choices,"Start",func():
		GameManager.difficulty=group.get_pressed_button().get_meta("difficulty")
		GameManager.skipTutorial=skip.button_pressed
		get_tree().change_scene_to_file("res://levels/story.tscn"))
	chosen.grab_focus()


func _on_load_pressed():
	_show_saves(true)


func _on_settings_pressed():
	Settings.open(self)


# Swaps the menu buttons for a scrollable grid of saved-game cards (and back).
func _show_saves(open:bool):
	for node in saves_view:
		box.remove_child(node)
		node.queue_free()
	saves_view.clear()
	var saves=Utils.listSaves()
	open=open and not saves.is_empty()
	play_button.visible=not open
	quit_button.visible=not open and not OS.has_feature("web") # a browser tab can't be quit from inside
	$CenterContainer/VBoxContainer/Settings.visible=not open
	load_button.visible=not open and not saves.is_empty()
	$CenterContainer/VBoxContainer/Spacer.visible=not open # the grid needs the room
	if not open:
		(play_button if play_button.visible else quit_button).grab_focus() # keyboard users start here
		return
	var scroll=ScrollContainer.new()
	scroll.custom_minimum_size=Vector2(700,320)
	scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	var grid=GridContainer.new()
	grid.columns=3
	grid.add_theme_constant_override("h_separation",16)
	grid.add_theme_constant_override("v_separation",16)
	scroll.add_child(grid)
	for save in saves:
		grid.add_child(_card(save))
	var back=_button("Back",220)
	back.pressed.connect(_show_saves.bind(false))
	back.shortcut=Utils.backShortcut() # Escape goes back
	back.shortcut_in_tooltip=false
	for node in [scroll,back]:
		box.add_child(node)
		saves_view.append(node)
	grid.get_child(0).grab_focus()

# "2026-12-13 09:58" -> "Dec 13, 2026 · 09:58"; anything unexpected is shown as stored.
func _pretty_date(stamp:String) -> String:
	var parts=stamp.split(" ")
	var ymd=parts[0].split("-") if parts.size()==2 else []
	if ymd.size()!=3 or int(ymd[1])<1 or int(ymd[1])>12:
		return stamp
	var months=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
	return "%s %d, %s · %s" % [months[int(ymd[1])-1],int(ymd[2]),ymd[0],parts[1]]

# One saved game: picture on top, then its name, date, place and a delete button.
# Clicking anywhere on the card (or Enter while it has focus) loads it.
func _card(save:Dictionary) -> PanelContainer:
	var normal=Utils.cardStyle(Utils.LAVENDER,Utils.PANEL)
	var active=Utils.cardStyle(Utils.GOLD,Color(0.22,0.14,0.4))
	var card=PanelContainer.new()
	card.add_theme_stylebox_override("panel",normal)
	card.focus_mode=Control.FOCUS_ALL
	card.mouse_default_cursor_shape=Control.CURSOR_POINTING_HAND
	for sig in [card.mouse_entered,card.focus_entered]:
		sig.connect(card.add_theme_stylebox_override.bind("panel",active))
	for sig in [card.mouse_exited,card.focus_exited]:
		sig.connect(card.add_theme_stylebox_override.bind("panel",normal))
	card.gui_input.connect(func(event):
		var clicked=event is InputEventMouseButton and event.pressed and event.button_index==MOUSE_BUTTON_LEFT
		if clicked or event.is_action_pressed("ui_accept"):
			_open_save(save))

	var column=VBoxContainer.new()
	column.add_theme_constant_override("separation",6)
	card.add_child(column)
	var picture=TextureRect.new() # the game as it looked when this save was made
	picture.custom_minimum_size=Vector2(192,108)
	picture.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	picture.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	picture.texture=Utils.saveThumbnail(save["id"])
	column.add_child(picture)
	var title=Utils.label(Utils.saveName(save),22,Utils.CREAM)
	title.custom_minimum_size.x=192 # long names are cut with "..." instead of widening the card
	title.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	column.add_child(title)
	column.add_child(Utils.label(_pretty_date(save["saved_at"]),16,Utils.MUTED))
	var bottom=HBoxContainer.new()
	var place=Utils.label(Utils.savePlace(save),16,Color(0.85,0.8,1))
	place.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	bottom.add_child(place)
	var rename_button=_icon_button(PENCIL_ICON)
	rename_button.pressed.connect(_ask_name.bind(save))
	bottom.add_child(rename_button)
	var delete_button=_icon_button(TRASH_ICON)
	delete_button.pressed.connect(_confirm_delete.bind(save))
	bottom.add_child(delete_button)
	column.add_child(bottom)
	return card

func _button(text:String,width:float) -> Button:
	var button:Button=quit_button.duplicate(0) # same look as Quit, without its signal connection
	button.text=text
	button.custom_minimum_size.x=width
	button.visible=true
	return button

func _open_save(save:Dictionary):
	GameManager.currentSaveId=save["id"]
	GameManager.pendingState=save["state"]
	GameManager.difficulty=save["difficulty"]
	get_tree().change_scene_to_file(save["level"])

func _icon_button(icon:Texture2D) -> Button:
	var button=_button("",44)
	button.custom_minimum_size.y=36
	button.icon=icon
	button.icon_alignment=HORIZONTAL_ALIGNMENT_CENTER
	return button

func _confirm_delete(save:Dictionary):
	var note=Utils.label("This cannot be undone.",16,Utils.MUTED)
	note.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	var cancel=Utils.popup(self,"Delete %s?" % Utils.saveName(save),note,"Delete",func():
		Utils.deleteSave(save["id"])
		_show_saves(true))
	cancel.grab_focus() # Enter cancels by default, never deletes

func _ask_name(save:Dictionary):
	Utils.askName(self,Utils.saveName(save),func(new_name):
		Utils.renameSave(save["id"],new_name)
		_show_saves(true))
