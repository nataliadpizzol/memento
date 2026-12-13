extends Node
# The player's preferences (kept in user://settings.cfg), the settings popup, and the soundtrack,
# which lives here so it plays on across scene changes and the pause menu.

const PATH = "user://settings.cfg"
const MUSIC = preload("res://assets/third_party/sunny_land/Sunny-land-assets-files/Sound/platformer_level03_loop.ogg")
const MUSIC_CREDIT = "Music by Pascal Belisle" # its license asks for credit
const TEXT_SPEEDS = {"Slow": 1.8, "Normal": 1.0, "Fast": 0.4} # multiplies the dialog's letter delays
const SFX_SAMPLE = preload("res://assets/audio/jump.wav") # played when the sound-effects slider is let go

var volumes = {"Master": 0.8, "Music": 0.5, "SFX": 0.8} # 0..1 per audio bus (default_bus_layout.tres)
var fullscreen = false
var text_speed = "Normal"

# The actions the player can rebind (project.godot's input map), in the order the Controls popup lists them.
const CONTROLS = {"left": "Move left", "right": "Move right", "jump": "Jump", "kneel": "Kneel", "explode": "Explode",
	"platform": "Platform", "pause": "Pause", "Enter": "Next line"}
const KEY_SLOTS = 3 # keys per action; jump has three by default

var _default_keys = {} # action -> physical keycodes, as project.godot sets them
var _key_buttons = {} # action -> its slot buttons, while the Controls popup is open
var _listening = [] # [action, slot] waiting for a key press, or empty

var _music = AudioStreamPlayer.new()
var _sample = AudioStreamPlayer.new()

func _ready():
	process_mode = Node.PROCESS_MODE_ALWAYS # keep the music going while the game is paused
	var cfg = ConfigFile.new()
	cfg.load(PATH) # a missing file means defaults
	for action in CONTROLS:
		_default_keys[action] = _keys(action)
		var saved = cfg.get_value("controls", action, false) # false: not rebound (a null default would log an error)
		if saved is Array and saved.size() <= KEY_SLOTS and saved.all(func(k): return k is int and OS.get_keycode_string(k) != ""):
			_set_keys(action, saved)
	for bus in volumes: # the file is user-editable: keep only sane values
		var v = cfg.get_value("volume", bus, volumes[bus])
		if v is float or v is int:
			volumes[bus] = clampf(v, 0.0, 1.0)
	fullscreen = cfg.get_value("display", "fullscreen", false) == true
	var speed = cfg.get_value("text", "speed", "Normal")
	text_speed = speed if speed is String and TEXT_SPEEDS.has(speed) else "Normal"
	_apply()

	_music.stream = MUSIC
	_music.bus = &"Music"
	_music.finished.connect(_music.play) # loop, whatever the file's import settings say
	add_child(_music)
	_music.play()
	_sample.stream = SFX_SAMPLE
	_sample.bus = &"SFX"
	add_child(_sample)

func textSpeed() -> float:
	return TEXT_SPEEDS[text_speed]

func _apply():
	for bus in volumes:
		AudioServer.set_bus_volume_db(AudioServer.get_bus_index(bus), linear_to_db(volumes[bus]))
	var mode = DisplayServer.WINDOW_MODE_FULLSCREEN if fullscreen else DisplayServer.WINDOW_MODE_WINDOWED
	if (DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN) != fullscreen: # don't un-maximize a window on every slider move
		DisplayServer.window_set_mode(mode)

func _changed():
	_apply()
	var cfg = ConfigFile.new()
	for bus in volumes:
		cfg.set_value("volume", bus, volumes[bus])
	cfg.set_value("display", "fullscreen", fullscreen)
	cfg.set_value("text", "speed", text_speed)
	for action in CONTROLS:
		if _keys(action) != _default_keys[action]: # unchanged actions follow project.godot if its defaults change
			cfg.set_value("controls", action, _keys(action))
	cfg.save(PATH)

# The settings popup. Changes apply (and are saved) as they are made; Done just closes it.
func open(parent: Node):
	var grid = GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 24)
	grid.add_theme_constant_override("v_separation", 14)
	var first: Control = null
	for row in [["Master volume", "Master"], ["Music", "Music"], ["Sound effects", "SFX"]]:
		var bus = row[1]
		var slider = HSlider.new()
		slider.custom_minimum_size = Vector2(260, 24)
		slider.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		slider.step = 5
		slider.value = volumes[bus] * 100
		slider.value_changed.connect(func(v):
			volumes[bus] = v / 100.0
			_changed())
		if bus == "SFX":
			slider.drag_ended.connect(func(_moved): _sample.play())
		_row(grid, row[0], slider)
		if first == null:
			first = slider

	var speeds = OptionButton.new()
	for name in TEXT_SPEEDS:
		speeds.add_item(name)
	speeds.selected = TEXT_SPEEDS.keys().find(text_speed)
	speeds.item_selected.connect(func(i):
		text_speed = TEXT_SPEEDS.keys()[i]
		_changed())
	_row(grid, "Text speed", speeds)

	var full = CheckButton.new()
	full.button_pressed = fullscreen
	full.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	full.toggled.connect(func(on):
		fullscreen = on
		_changed())
	_row(grid, "Fullscreen", full)

	var change = Button.new()
	change.text = "Change keys"
	change.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	change.pressed.connect(func(): _open_controls(parent, change))
	_row(grid, "Controls", change)

	var middle = VBoxContainer.new()
	middle.add_theme_constant_override("separation", 18)
	middle.add_child(grid)
	var credit = Utils.label(MUSIC_CREDIT, 14, Utils.MUTED)
	credit.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	middle.add_child(credit)
	_done_only(Utils.popup(parent, "Settings", middle, "Done", func(): pass)) # nothing to cancel: changes are live
	first.grab_focus()

# Hides a popup's Cancel and lets Escape press Done instead.
func _done_only(cancel: Button):
	cancel.hide()
	cancel.get_parent().get_child(1).shortcut = cancel.shortcut

func _row(grid: GridContainer, text: String, control: Control):
	grid.add_child(Utils.label(text, 20, Utils.CREAM))
	grid.add_child(control)

# ---- Controls ----

# The Controls popup, over the settings one: click a slot, then press the key for it.
func _open_controls(parent: Node, back_to: Control):
	var grid = GridContainer.new()
	grid.columns = 1 + KEY_SLOTS
	grid.add_theme_constant_override("h_separation", 12)
	grid.add_theme_constant_override("v_separation", 8)
	grid.tree_exiting.connect(func():
		_listening = []
		_key_buttons = {})
	for action in CONTROLS:
		grid.add_child(Utils.label(CONTROLS[action], 16, Utils.CREAM))
		_key_buttons[action] = []
		for slot in KEY_SLOTS:
			var button = Button.new()
			button.custom_minimum_size = Vector2(120, 34)
			button.add_theme_font_size_override("font_size", 14)
			button.pressed.connect(func():
				_show_keys() # a slot still waiting goes back to its key
				_listening = [action, slot]
				button.text = "Press key")
			grid.add_child(button)
			_key_buttons[action].append(button)
	_show_keys()

	var reset = Button.new()
	reset.text = "Reset keys"
	reset.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	reset.pressed.connect(func():
		_listening = []
		for action in CONTROLS:
			_set_keys(action, _default_keys[action])
		_show_keys()
		_changed())
	var middle = VBoxContainer.new()
	middle.add_theme_constant_override("separation", 18)
	middle.add_child(grid)
	middle.add_child(reset)
	_done_only(Utils.popup(parent, "Controls", middle, "Done", back_to.grab_focus))
	_key_buttons["left"][0].grab_focus()

# While a slot is waiting, the next key press goes to it; a click anywhere gives up waiting.
func _input(event):
	if _listening.is_empty():
		return
	if event is InputEventMouseButton and event.pressed:
		_listening = []
		_show_keys()
	elif event is InputEventKey and event.pressed and not event.echo and event.physical_keycode != KEY_NONE:
		get_viewport().set_input_as_handled() # the key is the new binding, not a menu press
		_bind(_listening[0], _listening[1], event.physical_keycode)
		_listening = []
		_show_keys()
		_changed()

# Puts key in that slot. An action that already had the key gets this slot's old key in its place,
# so a key never does two things and swapping two keys is one press.
func _bind(action: String, slot: int, key: int):
	var keys = _keys(action)
	var old = keys[slot] if slot < keys.size() else KEY_NONE
	for other in CONTROLS:
		var theirs = keys if other == action else _keys(other) # this action's own list stays local: InputMap drops a key held twice mid-swap
		var i = theirs.find(key)
		if i < 0:
			continue
		if old != KEY_NONE:
			theirs[i] = old
		else:
			theirs.remove_at(i)
		if other != action:
			_set_keys(other, theirs)
	if slot < keys.size():
		keys[slot] = key
	else:
		keys.append(key)
	_set_keys(action, keys)

func _show_keys():
	for action in _key_buttons:
		var keys = _keys(action)
		for slot in KEY_SLOTS:
			_key_buttons[action][slot].text = keyName(keys[slot]) if slot < keys.size() else "-"

func _keys(action: String) -> Array:
	return InputMap.action_get_events(action).filter(func(e): return e is InputEventKey).map(func(e): return e.physical_keycode)

func _set_keys(action: String, keys: Array):
	InputMap.action_erase_events(action)
	for key in keys:
		var event = InputEventKey.new()
		event.physical_keycode = key
		InputMap.action_add_event(action, event)

# A key's name on the player's own keyboard layout (an AZERTY Z, not W). Only a desktop window can look that up.
func keyName(physical: int) -> String:
	var layout_known = OS.has_feature("pc") and DisplayServer.get_name() != "headless"
	return OS.get_keycode_string(DisplayServer.keyboard_get_keycode_from_physical(physical) if layout_known else physical)

# An action's keys for hints, e.g. "Up, W or Space".
func keysText(action: String) -> String:
	var names = _keys(action).map(keyName)
	if names.is_empty():
		return "(no key)"
	return names[0] if names.size() == 1 else ", ".join(names.slice(0, -1)) + " or " + names[-1]
