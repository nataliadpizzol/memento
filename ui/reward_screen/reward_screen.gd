extends Node2D

@export var imgs:Array[String]
@onready var sprite=$Sprite2D

@onready var transition_node= $Transition
# Called when the node enters the scene tree for the first time.
func _ready():
	sprite.texture=load(imgs[GameManager.currentLevelNumber-1])
	$Subtitle.text="Memory %d of %d recovered!"%[GameManager.currentLevelNumber,imgs.size()]
	var stars=GameManager.lastStars
	$CenterContainer/VBoxContainer/Replay.visible=stars>0 # untimed (tutorial, Story): nothing to improve
	if stars>0:
		var before=Utils.recordRun(GameManager.currentLevel,stars,GameManager.lastTime)
		_show_stars(stars)
		_show_record(GameManager.lastTime,before,stars)
	var sparks=Utils.sparkles(190,24)
	sparks.position=sprite.position
	add_child(sparks)
	$CenterContainer/VBoxContainer/next.grab_focus() # Enter continues
	transition_node.play_out(2,0.7)



func _on_menu_pressed(): # the button reads "Save and Exit"
	var screenshot=get_viewport().get_texture().get_image() # before the naming popup covers the screen
	Utils.askName(self,Utils.currentSaveName(),func(save_name):
		Utils.writeSave(GameManager.nextLevel,GameManager.currentLevelNumber,{},screenshot) # resume at the level that comes next
		Utils.renameSave(GameManager.currentSaveId,save_name)
		get_tree().change_scene_to_file("res://ui/main.tscn"))


func _on_next_pressed():
	get_tree().change_scene_to_file(GameManager.nextLevel)


func _on_replay_pressed():
	GameManager.retrying=true
	get_tree().change_scene_to_file(GameManager.currentLevel)


const CHIME = preload("res://assets/audio/chime.wav")
const RECORD_AT = 0.9 # seconds after the screen opens that the time starts counting up
const COUNT_FOR = 0.9 # how long it counts
const GREEN = Color(0.55, 0.95, 0.6)

# The card beside the photo: this run's time counting up, then how it compares with the record.
# A beaten (or first) record gets a gold NEW BEST! stamp with a chime and sparkles.
func _show_record(seconds:float, before:Dictionary, stars:int):
	var old_time:float=before["time"]
	var new_best=old_time==0.0 or seconds<old_time
	var card=PanelContainer.new()
	var style=Utils.cardStyle(Utils.LAVENDER,Utils.PANEL)
	style.set_content_margin_all(18)
	card.add_theme_stylebox_override("panel",style)
	card.position=Vector2(774,214)
	card.custom_minimum_size=Vector2(320,0)
	var column=VBoxContainer.new()
	column.add_theme_constant_override("separation",10)
	card.add_child(column)
	column.add_child(Utils.label(GameManager.difficultyName().to_upper()+"  ·  YOUR TIME",14,Utils.MUTED))
	var clock=Utils.label(Utils.clockText(0),40,Utils.CREAM)
	column.add_child(clock)
	var compare=Utils.label("",16,Utils.MUTED)
	if old_time==0.0:
		compare.text="Your first record here"
	elif new_best:
		compare.text="Old best %s  (-%.2fs)"%[Utils.clockText(old_time),old_time-seconds]
		compare.add_theme_color_override("font_color",GREEN)
	else:
		compare.text="Best %s  (+%.2fs)"%[Utils.clockText(old_time),seconds-old_time]
	column.add_child(compare)
	if GameManager.difficulty!="speedrun":
		column.add_child(Utils.label("%ds to spare"%ceili(GameManager.lastTimeLeft),14,Utils.MUTED))
	if before["stars"]>0 and stars>before["stars"]:
		column.add_child(Utils.label("More stars than ever!",14,Utils.GOLD))
	for line in column.get_children().slice(2): # the comparison waits for the count to finish
		line.modulate.a=0.0
	add_child(card)

	var count=create_tween()
	count.tween_interval(RECORD_AT)
	count.tween_method(func(t): clock.text=Utils.clockText(t),0.0,seconds,COUNT_FOR).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	for line in column.get_children().slice(2):
		count.parallel().tween_property(line,"modulate:a",1.0,0.3).set_delay(COUNT_FOR)
	if new_best:
		count.tween_callback(func():
			clock.add_theme_color_override("font_color",Utils.GOLD)
			style.border_color=Utils.GOLD
			_stamp(card.position+Vector2(card.size.x/2,card.size.y+36))) # centred under the card

func _stamp(at:Vector2):
	var holder=Node2D.new() # rotates and scales the label around its centre
	holder.position=at
	holder.rotation=deg_to_rad(-6)
	holder.z_index=2
	var text=Utils.label("NEW BEST!",24,Utils.GOLD)
	text.add_theme_color_override("font_outline_color",Utils.PANEL)
	text.add_theme_constant_override("outline_size",8)
	text.position=-text.get_combined_minimum_size()/2
	holder.add_child(text)
	var sparks=Utils.sparkles(70,30)
	sparks.one_shot=true
	sparks.explosiveness=0.8
	holder.add_child(sparks)
	add_child(holder)
	holder.scale=Vector2.ONE*3
	holder.modulate.a=0.0
	var pop=create_tween().set_parallel()
	pop.tween_property(holder,"scale",Vector2.ONE,0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	pop.tween_property(holder,"modulate:a",1.0,0.15)
	var chime=AudioStreamPlayer.new()
	chime.stream=CHIME
	chime.bus=&"SFX"
	chime.autoplay=true
	holder.add_child(chime)

# Three stars under the photo, earned ones gold, popping in one after another once the screen has faded in.
func _show_stars(earned:int):
	for i in 3:
		var star=Polygon2D.new()
		star.polygon=Utils.starShape(20)
		star.color=Utils.GOLD if i<earned else Color(1,1,1,0.15)
		star.position=Vector2(576+(i-1)*56,516)
		star.scale=Vector2.ZERO
		add_child(star)
		create_tween().tween_property(star,"scale",Vector2.ONE,0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT).set_delay(0.9+i*0.25)
