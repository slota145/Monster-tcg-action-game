class_name HubHud
extends Control
## What is seen and touched in the town: a joystick under the left thumb, signs over people and places, words of those who live here.

const STICK := 85.0

var sim: HubSim
var view: HubView
var touch := Settings.is_phone()
var active := true
var move := Vector2.ZERO
## Words over somebody's head.
var _speaker: HubSim.Walker
var _words_ := ""
var _until := 0
var _finger := -1
var _from := Vector2.ZERO
var _free := Vector4.ZERO


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_free = UiTheme.safe_margins(get_viewport())
	resized.connect(func() -> void: _free = UiTheme.safe_margins(get_viewport()))


func _process(_delta: float) -> void:
	queue_redraw()


func speak(one: HubSim.Walker, words: String) -> void:
	_speaker = one
	_words_ = words
	_until = Time.get_ticks_msec() + 2200 + words.length() * 55


func release_all() -> void:
	_finger = -1
	move = Vector2.ZERO


## Fingers. Returns true when the touch was ours.
func finger(event: InputEvent) -> bool:
	if event is InputEventScreenTouch:
		var e := event as InputEventScreenTouch
		if e.pressed:
			touch = true
			if e.position.x < size.x * 0.5 and e.position.y > 110.0 and _finger < 0:
				_finger = e.index
				_from = e.position
				return true
		elif e.index == _finger:
			release_all()
			return true
	elif event is InputEventScreenDrag and (event as InputEventScreenDrag).index == _finger:
		var at := (event as InputEventScreenDrag).position
		var pull := at - _from
		if pull.length() > STICK:
			_from = at - pull.normalized() * STICK
		move = pull.limit_length(STICK) / STICK
		move = move if move.length() > 0.15 else Vector2.ZERO
		return true
	return false


func _draw() -> void:
	if sim == null or not active:
		return
	for one: HubSim.Walker in sim.walkers:  # names of those who are close
		var far := one.at.distance_to(sim.at)
		if far < 6.0 and not (one == _speaker and Time.get_ticks_msec() < _until):
			var at := view.on_screen(one.at, view.walkers[one.id].tall + 0.15)
			_line(UiTheme.TITLE_FONT, at, Heroes.get_hero(one.id).title, 26, Color(UiTheme.TEXT, smoothstep(6.0, 4.5, far)))
	if _speaker and Time.get_ticks_msec() < _until:
		_bubble(view.on_screen(_speaker.at, view.walkers[_speaker.id].tall + 0.25))
	if touch and view.landed():
		var at := _from if _finger >= 0 else Vector2(_free.x + 175.0, size.y - _free.w - 165.0)
		draw_circle(at, STICK + 14.0, Color(0.08, 0.07, 0.18, 0.38))
		draw_arc(at, STICK + 14.0, 0, TAU, 40, Color(UiTheme.SOFT, 0.5), 3.0, true)
		draw_circle(at + move * STICK, 38.0, Color(UiTheme.SOFT, 0.8 if _finger >= 0 else 0.4))


func _bubble(at: Vector2) -> void:
	var wide := 420.0
	var big := 23
	var tall := UiTheme.TEXT_FONT.get_multiline_string_size(_words_, HORIZONTAL_ALIGNMENT_CENTER, wide, big).y
	var text_wide := minf(wide, UiTheme.TEXT_FONT.get_string_size(_words_, HORIZONTAL_ALIGNMENT_LEFT, -1, big).x)
	var box := Rect2(at - Vector2(text_wide * 0.5 + 20.0, tall + 66.0), Vector2(text_wide + 40.0, tall + 50.0))
	box.position = box.position.clamp(Vector2(10, 10), size - box.size - Vector2(10, 10))
	draw_style_box(UiTheme.box(Color(UiTheme.NIGHT, 0.92), UiTheme.GOLD, 2, 16, Vector2.ZERO), box)
	if at.y > box.end.y:
		draw_colored_polygon([Vector2(at.x - 11, box.end.y), Vector2(at.x + 11, box.end.y), Vector2(at.x, box.end.y + 14)], UiTheme.GOLD)
	draw_string(UiTheme.TITLE_FONT, box.position + Vector2(20, 28), Heroes.get_hero(_speaker.id).title, HORIZONTAL_ALIGNMENT_CENTER, text_wide, 24, UiTheme.GOLD)
	draw_multiline_string(UiTheme.TEXT_FONT, box.position + Vector2(20, 54), _words_, HORIZONTAL_ALIGNMENT_CENTER, text_wide + 1.0, big, -1, UiTheme.TEXT)


func _line(font: Font, at: Vector2, words: String, big: int, color: Color) -> void:
	draw_string_outline(font, at - Vector2(160, 0), words, HORIZONTAL_ALIGNMENT_CENTER, 320.0, big, 7, Color(UiTheme.NIGHT, color.a))
	draw_string(font, at - Vector2(160, 0), words, HORIZONTAL_ALIGNMENT_CENTER, 320.0, big, color)
