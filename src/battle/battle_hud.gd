class_name BattleHud
extends Control
## What the player sees and touches in a fight: health, time, the skill buttons and the joystick.
## Touch: the left side of the screen moves, a button can be tapped (aims by itself) or dragged (aims by hand;
## back to its middle = cancel). On a computer the buttons only show the keys.

signal used(slot: int, aim: Vector2, by_hand: bool)

const KEYS: Array[String] = ["LPM", "Q", "E", "R", "F", "SPACJA"]
const STICK := 85.0
const DEAD := 0.25
const DRAG := 95.0

var sim: BattleSim
var me: BattleSim.Fighter
var view: BattleView
var touch := Settings.is_phone()
## Direction of the joystick.
var move := Vector2.ZERO
## Slot aimed by hand, or -1, and where to (length 0..1).
var aiming := -1
var aim := Vector2.ZERO
## The basic attack button is held.
var firing := false
var active := false
var _stick_finger := -1
var _stick_from := Vector2.ZERO
var _fingers: Dictionary[int, int] = {}  # finger -> slot
var _from: Dictionary[int, Vector2] = {}
var _dragged: Dictionary[int, bool] = {}
var _ghost: Array[float] = [1.0, 1.0]
var _font := UiTheme.TEXT_FONT
var _title_font := UiTheme.TITLE_FONT
var _free := Vector4.ZERO


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_free = UiTheme.safe_margins(get_viewport())
	resized.connect(func() -> void: _free = UiTheme.safe_margins(get_viewport()))


func _process(delta: float) -> void:
	for i: int in 2:
		_ghost[i] = move_toward(_ghost[i], sim.fighters[i].part(), delta * 0.25) if _ghost[i] > sim.fighters[i].part() else sim.fighters[i].part()
	queue_redraw()


func spot(slot: int) -> Vector2:
	var corner := size - Vector2(_free.z, _free.w)
	if not touch:
		return Vector2(size.x * 0.5 + ([-250, -150, -50, 50, 160, 265][slot] as int), corner.y - 48.0)
	return corner - [Vector2(120, 118), Vector2(282, 78), Vector2(262, 214), Vector2(140, 290), Vector2(410, 100), Vector2(395, 232)][slot]


func radius(slot: int) -> float:
	if not touch:
		return 46.0 if slot == 4 else 40.0
	return [80.0, 54.0, 54.0, 54.0, 62.0, 46.0][slot]


func release_all() -> void:
	_fingers.clear()
	_stick_finger = -1
	move = Vector2.ZERO
	aiming = -1
	firing = false


## Fingers. Returns true when the touch was ours.
func finger(event: InputEvent) -> bool:
	if not active:
		return false
	if event is InputEventScreenTouch:
		var e := event as InputEventScreenTouch
		return _press(e.index, e.position) if e.pressed else _lift(e.index, e.canceled)
	if event is InputEventScreenDrag:
		var e := event as InputEventScreenDrag
		if e.index == _stick_finger:
			var pull := e.position - _stick_from
			if pull.length() > STICK:  # the joystick follows a thumb that wanders off
				_stick_from = e.position - pull.normalized() * STICK
			move = pull.limit_length(STICK) / STICK
			if move.length() < 0.15:
				move = Vector2.ZERO
			return true
		if _fingers.has(e.index):
			var slot := _fingers[e.index]
			var pull := (e.position - _from[e.index]).limit_length(DRAG) / DRAG
			if pull.length() > DEAD:
				_dragged[e.index] = true
			if _dragged.get(e.index, false) and slot != BattleSim.DODGE:
				aiming = slot
				aim = pull
			return true
	return false


func _press(index: int, at: Vector2) -> bool:
	touch = true
	for slot: int in 6:
		if at.distance_to(spot(slot)) < radius(slot) * 1.18:
			_fingers[index] = slot
			_from[index] = at
			_dragged[index] = false
			if slot == 0:
				firing = true
			elif slot == BattleSim.DODGE:
				used.emit(slot, move, false)
			return true
	if at.x < size.x * 0.5 and at.y > 110.0 and _stick_finger < 0:
		_stick_finger = index
		_stick_from = at
		return true
	return false


func _lift(index: int, canceled: bool) -> bool:
	if index == _stick_finger:
		_stick_finger = -1
		move = Vector2.ZERO
		return true
	if not _fingers.has(index):
		return false
	var slot := _fingers[index]
	_fingers.erase(index)
	if slot == 0:
		firing = false
	elif slot != BattleSim.DODGE and not canceled:
		if not _dragged[index]:
			used.emit(slot, Vector2.ZERO, false)
		elif aiming == slot and aim.length() > DEAD:
			used.emit(slot, aim, true)
	if aiming == slot:
		aiming = -1
	return true


func _draw() -> void:
	if sim == null:
		return
	_draw_bars()
	if not active:
		return
	for f: BattleSim.Fighter in sim.fighters:
		if f.alive() and view.bodies[f.id].visible:
			_draw_small_bar(f)
	if touch:
		var at := _stick_from if _stick_finger >= 0 else Vector2(_free.x + 175.0, size.y - _free.w - 165.0)
		draw_circle(at, STICK + 14.0, Color(0.08, 0.07, 0.18, 0.38))
		draw_arc(at, STICK + 14.0, 0, TAU, 40, Color(UiTheme.SOFT, 0.5), 3.0, true)
		draw_circle(at + move * STICK, 38.0, Color(UiTheme.SOFT, 0.8 if _stick_finger >= 0 else 0.4))
	for slot: int in 6:
		_draw_button(slot)


func _draw_bars() -> void:
	var wide := minf(size.x * 0.34, 440.0)
	for i: int in 2:
		var f := sim.fighters[i]
		var left := i == me.id
		var x := _free.x + 78.0 if left else size.x - _free.z - wide - (78.0 if touch or true else 0.0)
		var bar := Rect2(x, _free.y + 28.0, wide, 26.0)
		draw_rect(bar.grow(4), Color(UiTheme.NIGHT, 0.88))
		var part := f.part()
		var color := Color("#58e08a") if left else Color("#ff5a4e")
		for entry: Array in [[_ghost[i], Color("#fff0b0")], [part, color]]:
			var w: float = wide * entry[0]
			draw_rect(Rect2(x if left else x + wide - w, bar.position.y, w, bar.size.y), entry[1])
		if f.shield > 0.0:
			var w := wide * clampf(f.shield / f.hero.health, 0.0, 1.0)
			draw_rect(Rect2(x if left else x + wide - w, bar.position.y, w, 9.0), Color("#ffe39a"))
		var power := wide * f.charge / BattleSim.FULL
		draw_rect(Rect2(x, bar.end.y + 7.0, wide, 8.0), Color(UiTheme.NIGHT, 0.88))
		draw_rect(Rect2(x if left else x + wide - power, bar.end.y + 7.0, power, 8.0), UiTheme.GOLD if f.charge < 100.0 else Color("#fff4c8"))
		var words := "%s  %s" % [f.hero.title, Elements.NAMES[f.hero.elements[0]].to_lower()]
		_words(_title_font, Vector2(x, _free.y + 21.0), words, 24, f.hero.color(), wide, HORIZONTAL_ALIGNMENT_LEFT if left else HORIZONTAL_ALIGNMENT_RIGHT)
		_words(_font, Vector2(x, bar.position.y + 21.0), str(ceili(f.health)), 20, Color.WHITE, wide - 12.0 if not left else wide, HORIZONTAL_ALIGNMENT_CENTER)
	var seconds := ceili(maxf(0.0, sim.limit - sim.time))
	_words(_title_font, Vector2(size.x * 0.5 - 60.0, _free.y + 52.0), str(seconds), 50, UiTheme.RED if seconds <= 10 else UiTheme.TEXT, 120.0, HORIZONTAL_ALIGNMENT_CENTER)


func _draw_small_bar(f: BattleSim.Fighter) -> void:
	var at := view.camera.unproject_position(view.bodies[f.id].position + Vector3.UP * 2.35)
	var box := Rect2(at.x - 44.0, at.y - 6.0, 88.0, 9.0)
	draw_rect(box.grow(2), Color(UiTheme.NIGHT, 0.85))
	draw_rect(Rect2(box.position, Vector2(box.size.x * f.part(), box.size.y)), Color("#58e08a") if f.team == me.team else Color("#ff5a4e"))
	var state := "Ogłuszenie" if f.stun > 0.0 else ("Spowolnienie" if f.slow > 0.0 else ("Płonie" if f.burn_left > 0.0 else ""))
	if state:
		_words(_font, box.position + Vector2(-40, -6), state, 17, UiTheme.GOLD, box.size.x + 80.0, HORIZONTAL_ALIGNMENT_CENTER)


func _draw_button(slot: int) -> void:
	var at := spot(slot)
	var r := radius(slot)
	var dodge := slot == BattleSim.DODGE
	var color := Color("#c8c0ff") if dodge else me.hero.color()
	var able := slot == 0 or sim.ready(me, slot)
	var held := slot in _fingers.values()
	draw_circle(at, r, Color(color.darkened(0.55) if able else Color("#1c1a33"), 0.82))
	if slot == 4:
		var part := me.charge / BattleSim.FULL
		draw_arc(at, r - 5.0, -PI * 0.5, -PI * 0.5 + TAU * part, 48, UiTheme.GOLD, 9.0, true)
		if able:
			var pulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.008)
			draw_arc(at, r + 6.0 + pulse * 5.0, 0, TAU, 48, Color(UiTheme.GOLD, 0.9 - pulse * 0.5), 5.0, true)
	draw_arc(at, r, 0, TAU, 48, Color.WHITE if held else (color if able else Color("#4a4668")), 5.0 if held else 3.0, true)
	_draw_symbol(slot, at, r * 0.5, Color.WHITE if able else Color(1, 1, 1, 0.35))
	var whole := BattleSim.DODGE_COOLDOWN if dodge else me.hero.skills[slot].cooldown
	var wait := me.waits[slot]
	if wait > 0.0 and whole > 1.0 and slot != 4:
		var pie := PackedVector2Array([at])
		for i: int in 25:
			pie.append(at + Vector2.UP.rotated(-TAU * wait / whole * i / 24.0) * (r - 3.0))
		draw_colored_polygon(pie, Color(0.03, 0.03, 0.1, 0.62))
		_words(_title_font, at + Vector2(-r, 12), "%.0f" % ceilf(wait), 34, Color.WHITE, r * 2.0, HORIZONTAL_ALIGNMENT_CENTER)
	if not touch:
		_words(_font, at + Vector2(-60, -r - 8.0), KEYS[slot], 18, UiTheme.SOFT, 120.0, HORIZONTAL_ALIGNMENT_CENTER)


## Simple signs, so a skill is known without reading.
func _draw_symbol(slot: int, at: Vector2, r: float, color: Color) -> void:
	if slot == BattleSim.DODGE:
		for i: int in 2:
			var x := at.x - r * 0.6 + i * r * 0.7
			draw_polyline([Vector2(x, at.y - r * 0.6), Vector2(x + r * 0.55, at.y), Vector2(x, at.y + r * 0.6)], color, 5.0, true)
		return
	var skill := me.hero.skills[slot]
	match skill.kind:
		Skill.Kind.SHOT:
			for i: int in skill.count:
				var way := Vector2.UP.rotated((i - (skill.count - 1) * 0.5) * 0.6)
				draw_line(at - way * r * 0.6 if skill.count == 1 else at + Vector2.DOWN * r * 0.6, at + way * r * 0.6, Color(color, color.a * 0.6), 4.0, true)
				draw_circle(at + way * r * 0.7, r * (0.45 if skill.radius > 0.7 else 0.26), color)
		Skill.Kind.SLASH:
			for i: int in 3:
				draw_arc(at + Vector2.DOWN * r * 0.7, r * (0.6 + i * 0.4), -PI * 0.78, -PI * 0.22, 16, color, 5.0, true)
		Skill.Kind.RUSH:
			draw_line(at + Vector2(-r, r) * 0.7, at + Vector2(r, -r) * 0.6, color, 6.0, true)
			draw_polyline([at + Vector2(0, -r * 0.7), at + Vector2(r, -r) * 0.7, at + Vector2(r * 0.7, 0)], color, 6.0, true)
		Skill.Kind.BLAST:
			draw_arc(at, r * 0.85, 0, TAU, 28, color, 4.0, true)
			for i: int in 8:
				var way := Vector2.UP.rotated(i * TAU / 8.0)
				draw_line(at + way * r * 0.15, at + way * r * (1.1 if skill.ultimate else 0.55), color, 4.0, true)
		Skill.Kind.LINE:
			for i: int in 3:
				var x := at.x + (i - 1) * r * 0.65
				var tall := r * (0.9 + 0.5 * (i % 2))
				draw_colored_polygon([Vector2(x - r * 0.34, at.y + r * 0.7), Vector2(x, at.y + r * 0.7 - tall), Vector2(x + r * 0.34, at.y + r * 0.7)], color)
		Skill.Kind.NOVA:
			for i: int in 3:
				draw_arc(at, r * (0.3 + i * 0.35), 0, TAU, 28, color, 4.0, true)
		Skill.Kind.SHIELD:
			draw_colored_polygon([at + Vector2(-0.7, -0.75) * r, at + Vector2(0.7, -0.75) * r, at + Vector2(0.7, 0.1) * r, at + Vector2(0, 0.95) * r, at + Vector2(-0.7, 0.1) * r], color)
		Skill.Kind.STORM:
			for i: int in 3:
				draw_arc(at, r * (0.35 + i * 0.32), i * 2.0, i * 2.0 + PI * 1.4, 24, color, 5.0, true)


func _words(font: Font, at: Vector2, words: String, big: int, color: Color, wide: float, align: HorizontalAlignment) -> void:
	draw_string_outline(font, at, words, align, wide, big, 7, Color(UiTheme.NIGHT, color.a))
	draw_string(font, at, words, align, wide, big, color)
