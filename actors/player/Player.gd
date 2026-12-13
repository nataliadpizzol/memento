extends CharacterBody2D

@export var initialX = 0
@export var initialY = 0
@export var health = 10
@export var speed = 400.0
@export var jump_velocity = -800
@export var gravity = 3000
@export_range(0.0, 1.0) var friction = 0.9
@export_range(0.0 , 1.0) var acceleration = 1
@export_range(0.0, 1.0) var resistance = 0.3

@export var jump_buffer_time = 0.075
var jump_buffer_counter =0

@export var coyote_time = 0.075
var coyote_counter =0

var double_jump_counter = 0

@onready var animated_sprite = get_node("AnimatedSprite2D")
@onready var anim = get_node("AnimationPlayer")

@export var platform= preload("res://objects/prefab/platform.tscn")
@export var platform_node: Node2D

@export var explosion = preload("res://objects/prefab/explosion.tscn")
@export var explosion_node: Node2D

@export var time=10.0
@export var timerNode:Timer



var respawning = false
var heading_to = Vector2.ZERO # where the current respawn tween is taking the player

# One rule in every level: a death sends the player back to the last lantern they lit (Checkpoint/lantern.tscn),
# or to the start, where a lantern is lit from the beginning. Platforms and explosions never change it.
var checkpoint: Node2D = null
var lantern=preload("res://objects/checkpoint/lantern.tscn")
const PLATFORM_SIZE=Vector2(94,38)*0.8 # platform.tscn's collision box times its scale; the sprite covers the same area
const FEET=34 # player's origin-to-feet plus a hair
const GRACE_MS = 1000 # after coming back, hazards can't hurt for this long (the player blinks)
var safe_until = 0

# The tutorial locks these until it has taught them.
var can_platform = true
var can_explode = true

# Kneeling: Otto crouches (the team's own crouch frame from the jump), fits through low gaps and shuffles along slowly.
const KNEEL_TEXTURE = preload("res://actors/player/sprites/jumping3.PNG")
const KNEEL_HEIGHT = 20.0 # capsule height while kneeling; standing is the scene's own
const KNEEL_SPEED = 0.35 # share of the walking speed
var kneeling = false
var _stand_height = 0.0
var _stand_y = 0.0

@onready var collider =get_node("CollisionShape2D")

@onready var camera = get_node("Camera2D")
@export var tilemap:TileMap


# Interpolation speed
@export var interp_speed = 1.25

# Lookahead distance
@export var lookahead = 250.0

var death_audio = preload("res://assets/audio/death.wav")
var jump_audio = preload("res://assets/audio/jump.wav")
var explosion_audio = preload("res://assets/audio/explosion.wav")
var wood_audio = preload("res://assets/audio/wood.wav")
var step_audio=preload("res://assets/audio/step.wav")

const WARN_SECONDS=10 # for the last this many seconds the clock turns red, pulses and ticks
@onready var clock_label:Label=get_node_or_null("../../UI/Timer")
@onready var tick_player:=AudioStreamPlayer.new() # its own player, so a tick never cuts off a jump or a death sound
var last_tick=0

@onready var audio_player = $AudioStreamPlayer2D

@export var levelNumber:int
@export var sceneName=""
@export var nextLevel= "" # every level sets its own
var nextLevelBool = false


var pause_menu=preload("res://ui/pause_menu.tscn")
var pause_menu_instance
var paused=false

@onready var pause_button = $"../../UI/Button"


@onready var transition_node= $"../../Transition"

@onready var reward = preload("res://objects/reward/reward.tscn")
@onready var rewardpos=$"../../Cherry".position
var rewardwait=true

var loading_next=false

#######################################################################################
func _ready():
	time=GameManager.levelTime(time) # Story: no clock; Relaxed: more time; Speedrun: as the level sets it
	position.x=initialX
	position.y=initialY
	collider.shape=collider.shape.duplicate() # its own copy: kneeling resizes it
	_stand_height=collider.shape.height
	_stand_y=collider.position.y
	var frames=animated_sprite.sprite_frames
	if not frames.has_animation("Kneel"):
		frames.add_animation("Kneel")
		frames.add_frame("Kneel",KNEEL_TEXTURE)
	var start_lantern=lantern.instantiate()
	start_lantern.lit=true
	start_lantern.position=Vector2(initialX-30,initialY) # just behind Otto; it settles onto the ground
	owner.add_child.call_deferred(start_lantern) # the level is still adding its own children

	# Camera limits = the TileMap's bounds in pixels (the tile size, not the deprecated render-quadrant size, which only matched by default).
	var used = Rect2(tilemap.get_used_rect())
	var tile = Vector2(tilemap.tile_set.tile_size)
	camera.limit_left = int(used.position.x * tile.x)
	camera.limit_top = int(used.position.y * tile.y)
	camera.limit_right = int(used.end.x * tile.x)
	camera.limit_bottom = int(used.end.y * tile.y)

	
	_snapshot_level()
	var state=GameManager.pendingState
	GameManager.pendingState={}
	if not state.is_empty():
		_restore.call_deferred(state) # deferred: the level is still being set up during _ready

	tick_player.stream=preload("res://assets/audio/tick.wav")
	add_child(tick_player)
	health=1
	paused=false
	transition_node.visible=false
	
	if time>0:
		timerNode.wait_time=time
	# Set before awaiting: spikes and platforms read currentLevelNumber in their own _ready().
	GameManager.currentLevel=sceneName
	GameManager.currentLevelNumber=levelNumber
	GameManager.nextLevel=nextLevel
	await transition_node.play_out(2,1.0)

	if time>0:
		timerNode.start(resume_time if resume_time>0 else -1.0)

	

	

#######################################################################################
# Mid-level saves: what the player has changed in the level, so a loaded game picks up where it left off.
# Hazards in motion (falling spikes, shots) are not saved; they simply restart their cycle.
var _initial_cells = {}  # path of each destroyable TileMap -> its cells when the level started
var _initial_bodies = [] # paths of the destroyable bodies (enemies) present when the level started
var resume_time = 0.0    # timer seconds left in the loaded save

func _snapshot_level():
	for node in get_tree().get_nodes_in_group("destroy"):
		if node is TileMap:
			_initial_cells[str(owner.get_path_to(node))]=node.get_used_cells(0)
		elif node is CollisionObject2D and not node.is_in_group("platform"):
			_initial_bodies.append(str(owner.get_path_to(node)))

func capture_state() -> Dictionary:
	var removed_cells={}
	for path in _initial_cells:
		var left={}
		for cell in owner.get_node(path).get_used_cells(0):
			left[cell]=true
		removed_cells[path]=_initial_cells[path].filter(func(c): return not left.has(c)).map(func(c): return [c.x,c.y])
	var at=heading_to if respawning else position
	return {
		"pos":[at.x,at.y],
		"time_left":timerNode.time_left,
		"extra":owner.capture_extra() if owner.has_method("capture_extra") else {}, # e.g. the tutorial step
		"platforms":get_tree().get_nodes_in_group("platform").map(func(p): return [p.position.x,p.position.y]),
		# the level's own lanterns only: the start one is added at run time and always lit
		"lit_lanterns":get_tree().get_nodes_in_group("lantern").filter(func(l): return l.lit and l.owner==owner).map(func(l): return str(owner.get_path_to(l))),
		"checkpoint":str(owner.get_path_to(checkpoint)) if is_instance_valid(checkpoint) else "",
		"removed_cells":removed_cells,
		"removed_bodies":_initial_bodies.filter(func(path):
			var node=owner.get_node_or_null(path)
			return node==null or node.is_queued_for_deletion()),
	}

# The save file is user-editable, so every value is type-checked and only tilemaps
# and bodies this level really has can be touched.
func _restore(state:Dictionary):
	var at=_vec(state.get("pos"))
	if at!=null:
		position=at
	var time_left=state.get("time_left")
	if time_left is float and is_finite(time_left):
		resume_time=clampf(time_left,0.0,time)
	var platforms=state.get("platforms")
	if platforms is Array:
		for p in platforms.slice(0,200):
			var where=_vec(p)
			if where!=null:
				var platform_temp=platform.instantiate()
				platform_temp.position=where
				platform_node.add_child(platform_temp)
	var removed_cells=state.get("removed_cells")
	if removed_cells is Dictionary:
		for path in removed_cells:
			if _initial_cells.has(path) and removed_cells[path] is Array:
				for c in removed_cells[path]:
					var cell=_vec(c)
					if cell!=null:
						owner.get_node(path).set_cell(0,Vector2i(cell),-1)
	var lit_lanterns=state.get("lit_lanterns")
	if lit_lanterns is Array:
		for path in lit_lanterns:
			var l=owner.get_node_or_null(NodePath(path)) if path is String else null
			if l!=null and l.is_in_group("lantern"):
				l.light(false)
	var saved_checkpoint=state.get("checkpoint")
	if saved_checkpoint is String and saved_checkpoint!="":
		var l=owner.get_node_or_null(NodePath(saved_checkpoint))
		if l!=null and l.is_in_group("lantern") and l.lit:
			checkpoint=l
	var extra=state.get("extra")
	if extra is Dictionary and owner.has_method("restore_extra"):
		owner.restore_extra(extra)
	var removed_bodies=state.get("removed_bodies")
	if removed_bodies is Array:
		for path in removed_bodies:
			if _initial_bodies.has(path):
				owner.get_node(path).queue_free()

func _vec(v):
	if v is Array and v.size()==2 and v[0] is float and v[1] is float and is_finite(v[0]) and is_finite(v[1]):
		return Vector2(v[0],v[1])
	return null


# Only a press no menu used: the Escape that closes the pause menu must not reopen it.
func _unhandled_input(event):
	if event.is_action_pressed("pause"):
		pauseMenu()

#######################################################################################
func _physics_process(delta):

	if nextLevelBool:
		GameManager.lastTimeLeft=timerNode.time_left if time>0 else 0.0
		GameManager.lastTime=time-GameManager.lastTimeLeft if time>0 else 0.0
		GameManager.lastStars=Utils.starsFor(GameManager.lastTimeLeft/time) if time>0 else 0
		anim.stop()
		var reward_instance = reward.instantiate()
		reward_instance.destination=camera.get_screen_center_position()+Vector2(0,-110) # above the celebrating player
		reward_instance.finished_animation.connect(_next_level_transition)
		reward_instance.position=rewardpos
		platform_node.add_child(reward_instance)
		nextLevelBool=false
		celebrate()
	
	
	var reading=GameManager.is_reading() # freezes the player and the clock
	if time>0:
		timerNode.paused=reading or loading_next # the clock freezes on the time that earned the stars
		_warn_clock()
	_show_clock()
	if health>0 and not respawning and not paused and not loading_next and not reading:
		var kneel=Input.is_action_pressed("kneel") and is_on_floor()
		_set_kneeling(kneel or (kneeling and not _room_to_stand())) # under a low ceiling he stays down
		handleMovement(delta)
		handleJump(delta)
		if can_platform and Input.is_action_just_pressed("platform"):
			createPlatform()
		if can_explode and Input.is_action_just_pressed("explode"):
			createExplosion()



#######################################################################################
# The last WARN_SECONDS: the clock goes red and gives a tick and a little jump each second.
func _warn_clock():
	var left=timerNode.time_left
	var second=ceili(left)
	if clock_label==null or left<=0 or second>WARN_SECONDS or health<=0 or loading_next:
		return
	var pulse=fmod(left,1.0) # near 1 just after the second ticks over, then fades to 0
	clock_label.modulate=Color(1,0.35,0.35).lerp(Color(1,0.15,0.15),pulse)
	clock_label.pivot_offset=clock_label.size/2
	clock_label.scale=Vector2.ONE*(1+0.25*pulse*pulse)
	if second!=last_tick:
		last_tick=second
		tick_player.play()

# The HUD clock: hidden without one (Story, tutorial), whole seconds on Relaxed, hundredths on Speedrun.
func _show_clock():
	if clock_label==null:
		return
	clock_label.visible=time>0
	if time<=0:
		return
	var left=timerNode.time_left
	if timerNode.is_stopped(): # not started yet (the level is fading in), or run out
		left=0.0 if health<=0 else (resume_time if resume_time>0 else time)
	clock_label.text="Time: %.2f" % left if GameManager.difficulty=="speedrun" else "Time: %d" % ceili(left)

func _on_timer_timeout():
	fullDeath()



######################################################################################
func resetPos():
	if loading_next or respawning or health<=0 or Time.get_ticks_msec()<safe_until: # health<=0: the clock ran out, the death screen is fading in
		return
	respawning=true
	audio_player.volume_db=0
	audio_player.stream=death_audio
	audio_player.play()
	var tween = get_tree().create_tween()
	var tween2= get_tree().create_tween()
	var tween5= get_tree().create_tween()
	tween.tween_property(animated_sprite,"modulate:g", 0.4,0.5)
	tween2.tween_property(animated_sprite,"modulate:b", 0.4,0.5)
	tween5.tween_property(animated_sprite, "rotation_degrees", 720, 0.5)

	await tween.finished
	await tween2.finished
	
	
	modulate.a=0
	collider.disabled=true
	animated_sprite.play("Idle") # avoids animation glitches
	# Player is invisible (modulate.a=0) here, so resetting the sprite early is unnoticeable.
	animated_sprite.modulate=Color(1, 1, 1, 1)
	animated_sprite.rotation_degrees=0
	await respawn(0.33)


func _respawn_point() -> Vector2:
	if is_instance_valid(checkpoint):
		return checkpoint.global_position-Vector2(0,FEET) # standing at the lantern
	return Vector2(initialX,initialY)


# Player stays invisible for wait_time, then fades back in at the last lit lantern (or at `at`).
func respawn(wait_time,at=null):
	_set_kneeling(false)
	heading_to=_respawn_point() if at==null else at
	velocity=Vector2.ZERO
	coyote_counter=0
	double_jump_counter=0
	jump_buffer_counter=0
	await get_tree().create_timer(wait_time).timeout
	var tween = create_tween().set_parallel()
	tween.tween_property(self,"position", heading_to,0.5)
	tween.tween_property(self,"modulate:a", 1,0.5)
	await tween.finished
	respawning=false
	collider.disabled=false
	safe_until=Time.get_ticks_msec()+GRACE_MS
	var blink=create_tween().set_loops(int(GRACE_MS/250.0))
	blink.tween_property(animated_sprite,"modulate:a",0.3,0.125)
	blink.tween_property(animated_sprite,"modulate:a",1.0,0.125)


#######################################################################################
func fullDeath():
	if loading_next:
		return
	health=0
	timerNode.stop()
	audio_player.volume_db=0
	audio_player.stream=death_audio
	audio_player.play()
	var tween = get_tree().create_tween()
	var tween2= get_tree().create_tween()
	var tween5= get_tree().create_tween()
	tween.tween_property(animated_sprite,"modulate:g", 0.2,2)
	tween2.tween_property(animated_sprite,"modulate:b", 0.2,2)
	tween5.tween_property(animated_sprite, "rotation_degrees", 1440, 2)
#	await tween.finished
#	await tween2.finished
	animated_sprite.modulate=Color(1, 1, 1, 1)
	animated_sprite.rotation_degrees=0
	await transition_node.play_in(4,1.0)
	self.queue_free()
	get_tree().change_scene_to_file("res://ui/death_screen.tscn")


#######################################################################################
func createPlatform():
	var below=Vector2(0,FEET+PLATFORM_SIZE.y/2) # from the player to the centre of a platform right under the feet
	# Pressed on the floor: raise the platform, and the player with it, to sit on top of the floor instead of inside it.
	var lift=0.0
	const MAX_LIFT=PLATFORM_SIZE.y+8 # a platform under feet on the floor is a hair more than its height inside it
	while lift<=MAX_LIFT and _platform_hits(global_position+below-Vector2(0,lift),func(t): return t is TileMap):
		lift+=2
	if lift>MAX_LIFT:
		lift=0.0 # still in tiles: that's a wall beside it, not a floor; place it as before
	# Never into another platform or spikes (a platform with spikes poking through is a death trap to respawn on).
	if _platform_hits(global_position+below-Vector2(0,lift),func(t): return t.is_in_group("platform") or t.is_in_group("spike") or t.get_parent().is_in_group("spike")):
		return
	position.y-=lift
	var where=position+below
	audio_player.volume_db=24
	audio_player.stream=wood_audio
	audio_player.play()
	var platform_temp = platform.instantiate()
	platform_temp.position = where
	platform_node.add_child(platform_temp)

# Whether a platform centred at this global point would overlap anything that is_blocker accepts.
func _platform_hits(centre:Vector2,is_blocker:Callable,size:=PLATFORM_SIZE-Vector2(2,2)) -> bool: # just touching a neighbour is fine
	var query=PhysicsShapeQueryParameters2D.new()
	var box=RectangleShape2D.new()
	box.size=size
	query.shape=box
	query.transform=Transform2D(0,centre)
	query.collide_with_areas=true
	query.exclude=[get_rid()]
	for hit in get_world_2d().direct_space_state.intersect_shape(query,32):
		if is_blocker.call(hit.collider):
			return true
	return false




#######################################################################################
func createExplosion():
	respawning=true
	modulate.a=0
	collider.disabled=true
	audio_player.volume_db=-5
	audio_player.stream=explosion_audio
	audio_player.play()
	var explosion_temp = explosion.instantiate()
	explosion_temp.position = Vector2(position.x,position.y)
	explosion_node.add_child(explosion_temp)
	await respawn(0.75) # like a death: back to the last lantern lit
	
	

#######################################################################################
func handleMovement(delta):
	var direction = Input.get_axis("left", "right")
	var blend
	if direction:
		if velocity.y == 0 and not kneeling:
			anim.play("Run")
			if not audio_player.is_playing():
				audio_player.volume_db=-20
				audio_player.stream=step_audio
				audio_player.play()
		blend =  1 - pow(0.5 , delta * acceleration *15)
		velocity.x = lerp(velocity.x,direction*speed*(KNEEL_SPEED if kneeling else 1.0),blend)
		if direction > 0:
			animated_sprite.flip_h=false
		else:
			animated_sprite.flip_h=true
	else:
		if velocity.y == 0 and not kneeling:
			anim.play("Idle")
			
		if is_on_floor():
			blend =  1 - pow(0.5 , delta * friction*15)
			velocity.x = lerp(velocity.x,0.0,blend)
		else:
			blend = 1 - pow(0.5 , delta * resistance*15)
			velocity.x = lerp(velocity.x,0.0,blend)

	move_and_slide()



#######################################################################################
# Shrinks the collider from the top, so the feet stay put. Standing up again is left to handleMovement's Idle/Run.
func _set_kneeling(on:bool):
	if on==kneeling:
		return
	kneeling=on
	collider.shape.height=KNEEL_HEIGHT if on else _stand_height
	collider.position.y=_stand_y+(_stand_height-collider.shape.height)/2
	if on:
		anim.stop()
		animated_sprite.play("Kneel")

# Whether the standing collider would fit here (a hair smaller, so resting on the floor doesn't count).
func _room_to_stand() -> bool:
	var standing=collider.shape.duplicate()
	standing.height=_stand_height-2
	var query=PhysicsShapeQueryParameters2D.new()
	query.shape=standing
	query.transform=global_transform*Transform2D(0,Vector2(collider.position.x,_stand_y))
	query.collision_mask=collision_mask
	query.exclude=[get_rid()]
	return get_world_2d().direct_space_state.intersect_shape(query,1).is_empty()


#######################################################################################
func handleJump(delta):
	if is_on_floor():
		coyote_counter = coyote_time
		double_jump_counter=0
	
	# Add the gravity.
	if not is_on_floor():
		velocity.y += gravity * delta
		if coyote_counter > 0:
			coyote_counter-= delta
		if jump_buffer_counter > 0 and double_jump_counter < 1:
			coyote_counter = 1 #to jump
			double_jump_counter+=1
			
		
	# Handle Jump.
	if Input.is_action_just_pressed("jump"):
		jump_buffer_counter = jump_buffer_time
	
	if jump_buffer_counter > 0:
		jump_buffer_counter -= delta
	
	if jump_buffer_counter > 0 and coyote_counter > 0:
		audio_player.volume_db=-10
		audio_player.stream=jump_audio
		audio_player.play()
		anim.play("Jump")
		velocity.y = jump_velocity
		jump_buffer_counter = 0
		coyote_counter = 0
	
	if velocity.y > 0:
		anim.play("Fall")
		
	if Input.is_action_just_released("jump"):
		if velocity.y < 0:
			velocity.y += 200
			
			
			
			
#############################################

func pauseMenu():
	
	if paused:
		pause_button.show()
		pause_button.set_disabled(false)
		pause_menu_instance.queue_free()
		get_tree().paused=false
	else:
		GameManager.pauseScreenshot=get_viewport().get_texture().get_image() # before the menu covers the level
		pause_button.hide()
		pause_button.set_disabled(true)
		pause_menu_instance=pause_menu.instantiate()
		pause_menu_instance.process_mode=Node.PROCESS_MODE_ALWAYS # keep running while the tree is paused
		pause_menu_instance.finished_pausing.connect(pauseMenu)
		platform_node.add_child(pause_menu_instance)
		get_tree().paused=true
	
	paused = not paused


func _on_button_pressed():
	pauseMenu()
	
# Joyful hops while the photo is on show. Only the sprite moves, so the body stays where it is.
func celebrate():
	anim.play("Jump")
	var hop=create_tween().set_loops(6).set_trans(Tween.TRANS_QUAD)
	hop.tween_property(animated_sprite,"position:y",-14.0,0.2).set_ease(Tween.EASE_OUT)
	hop.tween_property(animated_sprite,"position:y",0.0,0.2).set_ease(Tween.EASE_IN)
	hop.tween_callback(func(): animated_sprite.flip_h=not animated_sprite.flip_h) # look both ways between hops

func _next_level_transition():
	await transition_node.play_in(2,0.7)
	get_tree().change_scene_to_file("res://ui/reward_screen/reward_screen.tscn")
	GameManager.currentLevelNumber=levelNumber+1

	

	


