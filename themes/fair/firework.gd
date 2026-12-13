extends Area2D
# A stray firework rocket: flies at Otto, curving gently after him,
# and bursts on whatever it hits or when its fuse runs out.

const COLORS = [Color("#ffd27a"), Color("#ff7a9c"), Color("#7ae0ff"), Color("#b6ff8a")]
const BOOM = preload("res://assets/audio/explosion.wav")

@export var speed := 240.0
@export var turn_rate := 0.9 # radians per second; low enough to dodge
@export var fuse := 4.0 # seconds until it bursts on its own

var target: Node2D
var color: Color = COLORS.pick_random()

func _ready():
	var trail = Utils.sparkles(3, 24)
	trail.position = Vector2(-12, 0)
	add_child(trail)
	body_entered.connect(_on_body_entered)

func _draw():
	draw_line(Vector2(-16, 0), Vector2(-8, 0), Color("#6b4a3a"), 1.0) # stick
	draw_rect(Rect2(-8, -3, 12, 6), color)
	draw_rect(Rect2(-4, -3, 3, 6), Color("#fff1c4")) # stripe
	draw_colored_polygon(PackedVector2Array([Vector2(4, -4), Vector2(11, 0), Vector2(4, 4)]), Color("#fff1c4"))

func _physics_process(delta):
	fuse -= delta
	if fuse <= 0:
		burst()
		return
	if is_instance_valid(target):
		rotation = rotate_toward(rotation, (target.global_position - global_position).angle(), turn_rate * delta)
	position += Vector2.RIGHT.rotated(rotation) * speed * delta

func _on_body_entered(body):
	if body.is_in_group("player"):
		if body.respawning:
			return
		body.resetPos()
	burst()

func burst():
	var sparks = Utils.sparkles(3, 40)
	sparks.position = position
	sparks.one_shot = true
	sparks.explosiveness = 1.0
	sparks.spread = 180
	sparks.initial_velocity_min = 50
	sparks.initial_velocity_max = 170
	sparks.gravity = Vector2(0, 120)
	sparks.color = color
	sparks.finished.connect(sparks.queue_free)
	var boom = AudioStreamPlayer.new()
	boom.stream = BOOM
	boom.volume_db = -14
	boom.bus = &"SFX"
	boom.autoplay = true
	sparks.add_child(boom)
	get_parent().add_child(sparks)
	queue_free()
