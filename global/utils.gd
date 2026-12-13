extends Node

# user:// is writable in exported builds; res:// is read-only there.
const SAVE_PATH = "user://saves.json"

func saveGame(data: Dictionary):
	var file = FileAccess.open(SAVE_PATH, FileAccess.WRITE)
	if file == null:
		push_error("Could not save game: %s" % FileAccess.get_open_error())
		return
	file.store_line(JSON.stringify(data))

func loadGame() -> Dictionary:
	if not FileAccess.file_exists(SAVE_PATH):
		return {}
	var file = FileAccess.open(SAVE_PATH, FileAccess.READ)
	if file == null:
		return {}
	var data = JSON.parse_string(file.get_line())
	return data if data is Dictionary else {}

# ---- Save slots: any number of saved games, written only when the player chooses to save ----

# All usable saves, oldest first. The file is user-editable, so malformed entries
# and levels that are not scenes shipped with the game are dropped.
func listSaves() -> Array:
	var out = []
	var saves = loadGame().get("saves")
	if not saves is Array:
		return out
	for s in saves:
		if not (s is Dictionary and s.get("id") is float and s.get("level") is String):
			continue
		var level: String = s["level"]
		if level.count("/") == 2: # saved before the levels moved into levels/ ("res://level_4.tscn")
			level = "res://levels/" + level.get_file()
		if not (level.begins_with("res://") and level.ends_with(".tscn") and ResourceLoader.exists(level)):
			continue
		var number = s.get("number")
		out.append({"id": int(s["id"]), "level": level, "number": int(number) if number is float else 0,
			"saved_at": str(s.get("saved_at", "")).left(16),
			"name": str(s["name"]).left(NAME_LENGTH) if s.get("name") is String else "",
			# saves from before difficulties existed play on Relaxed
			"difficulty": s["difficulty"] if GameManager.DIFFICULTIES.has(s.get("difficulty")) else GameManager.DEFAULT_DIFFICULTY,
			"state": s.get("state") if s.get("state") is Dictionary else {}})
	return out

# Saves the current playthrough: overwrites its own slot, or creates a new one the first time.
# state is what Player.capture_state() returns; empty means "start of the level".
# screenshot becomes the picture shown next to the save in the list.
func writeSave(level: String, number: int, state: Dictionary = {}, screenshot: Image = null):
	var saves = listSaves()
	var entry = {"id": GameManager.currentSaveId, "level": level, "number": number, "state": state,
		"difficulty": GameManager.difficulty,
		"saved_at": Time.get_datetime_string_from_system(false, true).left(16)}
	var slot = -1
	var next_id = 1
	for i in saves.size():
		next_id = max(next_id, saves[i]["id"] + 1)
		if saves[i]["id"] == entry["id"]:
			slot = i
	if slot >= 0:
		entry["name"] = saves[slot]["name"] # saving again keeps the name the player gave it
		saves[slot] = entry
	else:
		entry["id"] = next_id
		GameManager.currentSaveId = next_id
		saves.append(entry)
	saveGame({"saves": saves})
	if screenshot != null and not screenshot.is_empty():
		screenshot.resize(256, 144, Image.INTERPOLATE_LANCZOS)
		screenshot.save_png(thumbnailPath(entry["id"]))

func deleteSave(id: int):
	saveGame({"saves": listSaves().filter(func(s): return s["id"] != id)})
	DirAccess.remove_absolute(thumbnailPath(id))

const NAME_LENGTH = 24

# The name the player gave a save, or "Game N" when they have not named it.
func saveName(save: Dictionary) -> String:
	return save["name"] if save.get("name", "") != "" else "Game %d" % save["id"]

# An empty name goes back to the default "Game N".
func renameSave(id: int, new_name: String):
	var saves = listSaves()
	for save in saves:
		if save["id"] == id:
			save["name"] = new_name.strip_edges().left(NAME_LENGTH)
			if save["name"] == "Game %d" % id: # the default typed back in is not a custom name
				save["name"] = ""
	saveGame({"saves": saves})

func thumbnailPath(id: int) -> String:
	return "user://save_%d.png" % id

# The picture stored with a save, or null when it has none (or the file is unreadable).
func saveThumbnail(id: int) -> Texture2D:
	if not FileAccess.file_exists(thumbnailPath(id)):
		return null
	var image = Image.load_from_file(thumbnailPath(id))
	return ImageTexture.create_from_image(image) if image != null and not image.is_empty() else null

# Where a save is in the game and on which difficulty, e.g. "Level 4 · Speedrun".
func savePlace(save: Dictionary) -> String:
	var place = "Level %d" % save["number"]
	if save["level"].ends_with("tutorial.tscn"):
		place = "Tutorial"
	elif save["level"].ends_with("final.tscn"):
		place = "Ending"
	return "%s · %s" % [place, GameManager.DIFFICULTIES[save["difficulty"]]["name"]]

# The name of the save this playthrough belongs to, or "" when it has not been saved or named yet.
func currentSaveName() -> String:
	var next_id = 1
	for save in listSaves():
		if save["id"] == GameManager.currentSaveId:
			return saveName(save) # named, or the default "Game N"
		next_id = max(next_id, save["id"] + 1)
	return "Game %d" % next_id # not saved yet: the name writeSave will give it


# ---- Stars: how much of the level's clock was left when the photo was reached ----
const STARS_PATH = "user://stars.cfg" # kept apart from saves.json, which saveGame rewrites whole

# shortcut: same thresholds for every level; give levels their own if some are too easy or hard.
func starsFor(fraction_left: float) -> int:
	return 3 if fraction_left >= 0.5 else 2 if fraction_left >= 0.25 else 1

# Keeps the best stars and the fastest finish per level, separately for each difficulty,
# and returns the records as they were before this run: {"stars": 0..3, "time": seconds} (0 = none yet).
# (Ratings from before difficulties existed sit in the file's old "best" section and are no longer read.)
func recordRun(level: String, stars: int, seconds: float) -> Dictionary:
	var key = level.get_file().get_basename() # "level_2": ConfigFile keys can't hold "res://"
	var section = GameManager.difficulty
	var cfg = ConfigFile.new()
	cfg.load(STARS_PATH) # a missing file just means no records yet
	var best_stars = cfg.get_value(section, key + "_stars", 0)
	best_stars = clampi(best_stars, 0, 3) if best_stars is int else 0 # the file is user-editable
	var best_time = cfg.get_value(section, key + "_time", 0.0)
	best_time = best_time if best_time is float and is_finite(best_time) and best_time > 0 else 0.0
	if stars > best_stars:
		cfg.set_value(section, key + "_stars", stars)
	if best_time == 0.0 or seconds < best_time:
		cfg.set_value(section, key + "_time", seconds)
	cfg.save(STARS_PATH)
	return {"stars": best_stars, "time": best_time}

# 83.456 -> "1:23.46"; 9.5 -> "0:09.50"
func clockText(seconds: float) -> String:
	var hundredths = roundi(seconds * 100)
	return "%d:%02d.%02d" % [hundredths / 6000, hundredths / 100 % 60, hundredths % 100]

# Five-pointed star outline for a Polygon2D, centred on the origin, point up.
func starShape(radius: float) -> PackedVector2Array:
	var points = PackedVector2Array()
	for i in 10:
		points.append(Vector2.from_angle(TAU * i / 10 - PI / 2) * (radius if i % 2 == 0 else radius * 0.45))
	return points

func _ready():
	_carry_over_old_saves()
	get_tree().node_added.connect(_follow_mouse_with_focus)
	assert(starsFor(1.0) == 3 and starsFor(0.5) == 3 and starsFor(0.3) == 2 and starsFor(0.1) == 1 and starsFor(0.0) == 1)
	assert(clockText(83.456) == "1:23.46" and clockText(9.5) == "0:09.50" and clockText(59.999) == "1:00.00")


# The game used to be called "trab", and desktop Godot keeps user:// in a folder named after the game.
# The first time the renamed game starts, copy the saves, settings and stars over (the old folder stays as a backup).
# Runs before Settings (a later autoload) reads its file. The web build's storage doesn't depend on the name.
func _carry_over_old_saves():
	var old = OS.get_user_data_dir().get_base_dir().path_join("trab")
	if OS.has_feature("web") or not DirAccess.dir_exists_absolute(old) or not DirAccess.get_files_at("user://").is_empty():
		return
	for file in DirAccess.get_files_at(old):
		var err = DirAccess.copy_absolute(old.path_join(file), OS.get_user_data_dir().path_join(file))
		if err != OK:
			push_error("Could not carry over %s from the old save folder: %s" % [file, error_string(err)])


# Gives a hazard's sprite a level's own look, stretched over the footprint the old texture covered.
func reskin(sprite: Sprite2D, texture: Texture2D):
	if texture:
		sprite.scale *= sprite.texture.get_size() / texture.get_size()
		sprite.texture = texture

# Moves a thing that stands on the ground (lantern, Mary) so its origin, at its feet, is on the top of the ground there.
# Works placed a little above the ground or a little sunk in. Reads the tiles, not the physics world:
# on a level's first frames its tile collision doesn't exist yet, so a ray would fall straight through.
func standOnGround(thing: Node2D, tiles: TileMap):
	var cell = tiles.local_to_map(tiles.to_local(thing.global_position))
	if _solidCell(tiles, cell):
		while _solidCell(tiles, cell + Vector2i.UP): # sunk in: climb to the top
			cell += Vector2i.UP
	else:
		for i in 64: # in the air: drop to the first solid tile, at most 64 tiles down
			cell += Vector2i.DOWN
			if _solidCell(tiles, cell):
				break
		if not _solidCell(tiles, cell):
			return
	var top = tiles.map_to_local(cell) - Vector2(0, tiles.tile_set.tile_size.y / 2.0)
	thing.global_position.y = tiles.to_global(top).y

func _solidCell(tiles: TileMap, cell: Vector2i) -> bool:
	var data = tiles.get_cell_tile_data(0, cell)
	return data != null and data.get_collision_polygons_count(0) > 0

# ---- Shared popup UI (main menu, pause menu and reward screen) ----
const FONT = preload("res://assets/fonts/dogica_pixel/DogicaPixel.ttf")
const GOLD = Color(1, 0.82, 0.4)
const LAVENDER = Color(0.42, 0.33, 0.72)
const MUTED = Color(0.6, 0.55, 0.8) # secondary text
const CREAM = Color(1, 0.88, 0.55) # titles
const PANEL = Color(0.13, 0.08, 0.25) # card and popup background
const BUTTON_SIZE = Vector2(220, 48) # every text button; ui_theme.tres holds the rest of the look

var _sparkle_texture: ImageTexture

# Twinkling gold "+" specks scattered within radius; used by the photo pickup and its reveal.
func sparkles(radius: float, amount: int) -> CPUParticles2D:
	if _sparkle_texture == null:
		var image = Image.create(5, 5, false, Image.FORMAT_RGBA8)
		for i in 5:
			image.set_pixel(i, 2, Color.WHITE)
			image.set_pixel(2, i, Color.WHITE)
		_sparkle_texture = ImageTexture.create_from_image(image)
	var twinkle = Curve.new() # grow in, shrink out
	twinkle.add_point(Vector2(0, 0))
	twinkle.add_point(Vector2(0.5, 1))
	twinkle.add_point(Vector2(1, 0))
	var particles = CPUParticles2D.new()
	particles.texture = _sparkle_texture
	particles.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	particles.amount = amount
	particles.lifetime = 0.8
	particles.emission_shape = CPUParticles2D.EMISSION_SHAPE_SPHERE
	particles.emission_sphere_radius = radius
	particles.gravity = Vector2(0, -15)
	particles.scale_amount_min = 0.5
	particles.scale_amount_max = 1.4
	particles.scale_amount_curve = twinkle
	particles.color = Color(1, 0.93, 0.6)
	return particles

func cardStyle(border: Color, background: Color) -> StyleBoxFlat:
	var style = StyleBoxFlat.new()
	style.bg_color = background
	style.border_color = border
	style.set_border_width_all(2)
	style.set_corner_radius_all(8)
	style.set_content_margin_all(10)
	return style

func label(text: String, font_size: int, color: Color) -> Label:
	var node = Label.new()
	node.text = text
	node.add_theme_font_override("font", FONT)
	node.add_theme_font_size_override("font_size", font_size)
	node.add_theme_color_override("font_color", color)
	return node

# Hovering a menu control moves the keyboard highlight there, so mouse and keys never show two selections.
# Only while a menu already has focus: in play nothing does, and Space must not press a hovered button.
func _follow_mouse_with_focus(node: Node):
	if node is Control:
		node.mouse_entered.connect(func():
			if node.focus_mode == Control.FOCUS_ALL and node.is_visible_in_tree() and node.get_viewport().gui_get_focus_owner() != null:
				node.grab_focus())

# A shortcut for Escape (ui_cancel) and any other actions given.
func backShortcut(extra: Array = []) -> Shortcut:
	var shortcut = Shortcut.new()
	for action in ["ui_cancel"] + extra:
		var event = InputEventAction.new()
		event.action = action
		shortcut.events.append(event)
	return shortcut

func _popupButton(text: String) -> Button: # looks come from ui_theme.tres
	var button = Button.new()
	button.text = text
	button.custom_minimum_size = BUTTON_SIZE
	return button

# A small popup over a dimmed screen: title, one control, then Cancel and a confirm button.
# Confirming runs on_confirm and closes it. Escape cancels; closing gives focus back to what had it.
# Returns the Cancel button (callers that hide it should move its shortcut to the confirm button).
func popup(parent: Node, title: String, middle: Control, confirm_text: String, on_confirm: Callable) -> Button:
	var had_focus = parent.get_viewport().gui_get_focus_owner()
	var dim = ColorRect.new() # also blocks clicks on whatever is underneath
	dim.color = Color(0.03, 0.02, 0.08, 0.75)
	dim.size = parent.get_viewport().get_visible_rect().size
	var center = CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_FULL_RECT)
	dim.add_child(center)
	var panel = PanelContainer.new()
	var style = cardStyle(GOLD, PANEL)
	style.set_content_margin_all(28)
	panel.add_theme_stylebox_override("panel", style)
	center.add_child(panel)
	var column = VBoxContainer.new()
	column.add_theme_constant_override("separation", 18)
	panel.add_child(column)
	var heading = label(title, 32, CREAM)
	heading.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	column.add_child(heading)
	column.add_child(middle)
	var buttons = HBoxContainer.new()
	buttons.alignment = BoxContainer.ALIGNMENT_CENTER
	buttons.add_theme_constant_override("separation", 16)
	column.add_child(buttons)
	var cancel = _popupButton("Cancel")
	cancel.pressed.connect(dim.queue_free)
	cancel.shortcut = backShortcut()
	cancel.shortcut_in_tooltip = false
	dim.tree_exited.connect(func():
		if is_instance_valid(had_focus) and had_focus.is_visible_in_tree():
			had_focus.grab_focus())
	var confirm = _popupButton(confirm_text)
	confirm.pressed.connect(func():
		on_confirm.call()
		dim.queue_free())
	buttons.add_child(cancel)
	buttons.add_child(confirm)
	parent.add_child(dim)
	return cancel

# "Name this game" popup. on_named receives the typed name (possibly empty) when the player confirms.
func askName(parent: Node, initial: String, on_named: Callable):
	var edit = LineEdit.new()
	edit.text = initial
	edit.placeholder_text = "Name (optional)"
	edit.max_length = NAME_LENGTH
	edit.custom_minimum_size.x = 340
	var cancel = popup(parent, "Name this game", edit, "Save", func(): on_named.call(edit.text))
	edit.text_submitted.connect(func(_text): cancel.get_parent().get_child(1).pressed.emit()) # Enter = Save
	edit.grab_focus()
	edit.select_all()
