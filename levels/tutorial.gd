extends Node2D
# Each step shows one line and ends once the player has actually done what it teaches.

const EXPLODE_STEP = 2
const PLATFORM_STEP = 7
var lines:Array[String] = [ # the keys named are the player's own (Settings > Controls)
	"I remember this... The woods I grew up in, long before I met Mary.",
	"Press %s to go left and %s to go right!" % [Settings.keysText("left"),Settings.keysText("right")],
	"A trunk blocks the way. Stand next to it and press %s to explode!" % Settings.keysText("explode"),
	"...And you come back at the last lantern you lit! Walk through the gap to light the next one.",
	"Press %s to jump!" % Settings.keysText("jump"),
	"Now jump, and press %s again while you're still in the air: a double jump takes you much higher!" % Settings.keysText("jump"),
	"Hold %s to kneel. Kneeling, you can shuffle through low gaps and duck under things that fly at you." % Settings.keysText("kneel"),
	"Press %s to place a platform under your feet!" % Settings.keysText("platform"),
	"...And it holds you up! Climb to the photo. In later memories, reach it before the clock runs out!",
]
@onready var lantern = $Lantern1 # lit by walking past: from then on, every fall or explosion comes back here
var index=0
@onready var player = $Player/Player

func _ready():
	GameManager.end_dialog() # drop a box left over from a restart
	GameManager.retrying=false # the tutorial's hints are needed to play, so they always show
	# Deferred: launched as the first scene (editor, autopilot check) the root can't take the text box during _ready.
	GameManager.start_dialog.call_deferred(Vector2(75,410),lines,false)
	_unlock()
	_advance_intro_later()
	if OS.is_debug_build() and OS.get_environment("MEMENTO_AUTOPLAY")=="1": # self-check: play the whole tutorial
		await get_tree().create_timer(3.0).timeout
		await _run_autopilot(true)
		print("AUTOPLAY reached_photo=",player.loading_next," index=",index," pos=",player.position)
		get_tree().quit()

# The opening line needs no key press: it moves on by itself after a few seconds.
func _advance_intro_later():
	await get_tree().create_timer(4.0).timeout
	if index==0 and is_inside_tree():
		_advance()

func _exit_tree():
	GameManager.end_dialog()

func _process(_delta):
	if index<lines.size()-1 and _step_done():
		_advance()

# ---- Debug autopilot -------------------------------------------------------
# Tab plays the current step with simulated key presses, exactly as a player would.
# Shift+Tab plays everything through to the photo.
const AUTO_ACTIONS = ["left","right","explode","jump","kneel","platform"]
const PLATFORM_X = 790.0      # where the autopilot builds its platform, right by the cliff
const PLATFORM_HEIGHT = 120.0 # how far above the ground it builds it
const CLIFF_TOP_Y = 272.0     # top of the ledge the photo sits on (tile row 17)
const FEET = 31.0             # player origin to the bottom of its collider
var auto_running=false
var auto_platform=false
var auto_platform_top=0.0

func _unhandled_key_input(event):
	if OS.is_debug_build() and event.pressed and not event.echo and event.keycode==KEY_TAB and not auto_running:
		_run_autopilot(event.shift_pressed)

func _run_autopilot(to_the_end:bool):
	auto_running=true
	await get_tree().physics_frame # presses made in the physics step are seen by the Player this tick
	while not player.loading_next:
		var step=index
		await _autoplay(step)
		_release_all()
		if not to_the_end or step==lines.size()-1:
			break
		for i in 120: # let the step register before playing the next one
			if index!=step:
				break
			await get_tree().physics_frame
		if index==step:
			break
	auto_running=false

func _autoplay(step:int):
	match step:
		0: _advance()
		1: await _walk_to(player.initialX+90)
		2:
			await _walk_to(236) # up against the trunk
			await _tap("explode")
			await _respawned()
		3: await _walk_to(lantern.position.x+30)
		4, 5: await _double_jump_to(player.position.x)
		6: await _hold("kneel",20)
		7: await _build_platform()
		_: # climb to the photo: onto the platform, up the cliff, then walk to it
			if not auto_platform:
				await _build_platform()
			await _walk_to(PLATFORM_X-66) # just left of the platform, so the jump goes up beside it
			await _double_jump_to(PLATFORM_X,auto_platform_top)
			await _double_jump_to(900,CLIFF_TOP_Y)
			await _walk_to(1060)

func _build_platform():
	await _walk_to(PLATFORM_X)
	var top=player.position.y-PLATFORM_HEIGHT
	await _double_jump_to(PLATFORM_X,INF,func(): return player.position.y<=top)
	auto_platform_top=player.position.y+player.FEET # the platform's top is right under the feet
	await _tap("platform")
	await _respawned()
	auto_platform=true

func _release_all():
	for action in AUTO_ACTIONS:
		if Input.is_action_pressed(action): # releasing an idle key would still count as "just released"
			Input.action_release(action)

func _tap(action:String):
	Input.action_press(action)
	await get_tree().physics_frame
	Input.action_release(action)

func _hold(action:String,frames:int):
	Input.action_press(action)
	for i in frames:
		await get_tree().physics_frame
	Input.action_release(action)

func _respawned():
	await get_tree().physics_frame
	while player.respawning:
		await get_tree().physics_frame

# Presses left/right toward target_x, easing off early so the player stops on it.
func _steer(target_x:float):
	var ahead=player.position.x+player.velocity.x*0.1
	if ahead<target_x-3:
		Input.action_release("left")
		Input.action_press("right")
	elif ahead>target_x+3:
		Input.action_release("right")
		Input.action_press("left")
	else:
		Input.action_release("left")
		Input.action_release("right")

func _walk_to(target_x:float):
	var blocked=0
	for i in 600:
		if player.loading_next or (absf(player.position.x-target_x)<5 and absf(player.velocity.x)<30):
			break
		_steer(target_x)
		blocked=blocked+1 if player.is_on_wall() and absf(player.velocity.x)<1 else 0
		if blocked>10: # something solid is in the way
			break
		await get_tree().physics_frame
	Input.action_release("left")
	Input.action_release("right")

# Jumps, jumps again at the top of the arc, and steers toward target_x until landing (or until stop() is true).
# It only moves sideways once its feet are above above_y, so it rises beside a ledge instead of under it.
func _double_jump_to(target_x:float,above_y:float=INF,stop:Callable=func(): return false):
	# Start from the ground: a press while still falling from the last step is spent on a weak jump.
	for i in 120:
		if player.is_on_floor() or player.respawning or player.loading_next:
			break
		await get_tree().physics_frame
	# A frame apart from the last call's release: pressed and released in one frame, the Player jumps and cuts it short.
	await get_tree().physics_frame
	Input.action_press("jump")
	for i in 10: # wait for lift-off
		await get_tree().physics_frame
		if not player.is_on_floor():
			break
	var jumps=1
	for i in 600:
		if player.is_on_floor() or player.respawning or player.loading_next or stop.call():
			break
		_steer(target_x if player.position.y+FEET<above_y else player.position.x)
		if jumps==1 and player.velocity.y>=0:
			Input.action_release("jump")
			await get_tree().physics_frame
			Input.action_press("jump")
			jumps=2
		await get_tree().physics_frame
	_release_all()

func _advance():
	index+=1
	_unlock()
	GameManager.nextLine()
	_hide_final_line_later()

# The closing hint stays for a few seconds, then the text box goes away.
func _hide_final_line_later():
	if index==lines.size()-1:
		await get_tree().create_timer(8.0).timeout
		GameManager.end_dialog()

# Mid-level saves keep the tutorial step, so a loaded game shows the hint it left off at.
func capture_extra() -> Dictionary:
	return {"step":index}

func restore_extra(extra:Dictionary):
	var step=extra.get("step")
	if not (step is float and is_finite(step)):
		return
	index=clampi(int(step),0,lines.size()-1)
	_unlock()
	GameManager.end_dialog() # drop the first hint shown on entering the level
	GameManager.start_dialog(Vector2(75,410),lines,false,index)
	_hide_final_line_later()

func _unlock():
	player.can_explode = index>=EXPLODE_STEP
	player.can_platform = index>=PLATFORM_STEP

func _step_done() -> bool:
	match index:
		0: return false # advances on a timer, see _advance_intro_later
		1: return absf(player.position.x-player.initialX)>60
		2: return _trunk_open() # the consequence is only explained once the trunk is really gone
		3: return lantern.lit # walked through the gap to it
		4: return player.velocity.y<0 and not player.respawning
		5: return player.double_jump_counter>0 and player.velocity.y<0 and not player.respawning # the second jump is under way
		6: return player.kneeling
		7: return not get_tree().get_nodes_in_group("platform").is_empty()
	return false

# True once the lower trunk tiles (columns 16-17, rows 35-37) are blown away, leaving a gap to walk through.
func _trunk_open() -> bool:
	for x in [16,17]:
		for y in [35,36,37]:
			if $TilesExplosions.get_cell_source_id(0,Vector2i(x,y))!=-1:
				return false
	return true
