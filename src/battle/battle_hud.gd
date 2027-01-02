class_name BattleHud
extends Control
## What the player sees and touches in a fight: health, time, the skill buttons and the joystick.
## Touch: the left side of the screen moves, a button can be tapped (aims by itself) or dragged (aims by hand;
## back to its middle = cancel). On a computer the buttons only show the keys.

signal used(slot: int, aim: Vector2, by_hand: bool)
## The button of Trick.NOTE is not held any more.
signal let_go

const KEYS: Array[String] = ["LPM", "Q", "E", "R", "F", "SPACJA", "C"]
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
## The basic attack was pressed since the last look; battle.gd clears it.
var tapped := false
var active := false
var _stick_finger := -1
var _stick_from := Vector2.ZERO
var _fingers: Dictionary[int, int] = {}  # finger -> slot
var _from: Dictionary[int, Vector2] = {}
var _dragged: Dictionary[int, bool] = {}
## The finger that holds a note: a stolen one is gone from its button as soon as it is sung.
var _singing: Dictionary[int, bool] = {}
var _ghost: Array[float] = [1.0, 1.0]
## How much the health bars jump after a blow, and how red the edges of the screen are after one that hit me.
var _jolt: Array[float] = [0.0, 0.0]
var _pain := 0.0
## How dark it is around me (Trick.NIGHT), 0-1.
var _night := 0.0
var _font := UiTheme.TEXT_FONT
var _title_font := UiTheme.TITLE_FONT
var _free := Vector4.ZERO
## Pictures of the cards on the buttons; kept here, because drawing does not keep them alive.
var _pictures: Dictionary[StringName, Texture2D] = {}


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	_free = UiTheme.safe_margins(get_viewport())
	resized.connect(func() -> void: _free = UiTheme.safe_margins(get_viewport()))


func _process(delta: float) -> void:
	for i: int in 2:
		_ghost[i] = move_toward(_ghost[i], sim.fighters[i].part(), delta * 0.25) if _ghost[i] > sim.fighters[i].part() else sim.fighters[i].part()
		_jolt[i] = maxf(0.0, _jolt[i] - delta * 4.0)
	_pain = maxf(0.0, _pain - delta * 2.0)
	_night = move_toward(_night, 1.0 if sim.in_night(me) else 0.0, delta * 3.0)
	queue_redraw()


## A blow landed on a fighter (Impact.Weight 0..3).
func struck(f: BattleSim.Fighter, weight: int) -> void:
	_jolt[f.id] = maxf(_jolt[f.id], [0.25, 0.5, 0.8, 1.0][weight])
	if f == me:
		_pain = maxf(_pain, [0.0, 0.35, 0.65, 1.0][weight])


func spot(slot: int) -> Vector2:
	var corner := size - Vector2(_free.z, _free.w)
	if not touch:
		return Vector2(size.x * 0.5 + ([-250, -150, -50, 50, 160, 265, -350][slot] as int), corner.y - 48.0)
	return corner - [Vector2(120, 118), Vector2(282, 78), Vector2(262, 214), Vector2(140, 290), Vector2(410, 100), Vector2(395, 232), Vector2(272, 348)][slot]


func radius(slot: int) -> float:
	if not touch:
		return 46.0 if slot == 4 else 40.0
	return [80.0, 54.0, 54.0, 54.0, 62.0, 46.0, 52.0][slot]


func release_all() -> void:
	let_go.emit()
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
			if _dragged.get(e.index, false) and slot != BattleSim.DODGE and not _singing.get(e.index, false):
				aiming = slot
				aim = pull
			return true
	return false


func _press(index: int, at: Vector2) -> bool:
	touch = true
	for slot: int in 7:
		if slot == BattleSim.ROLE and me.skill(slot) == null:
			continue
		if at.distance_to(spot(slot)) < radius(slot) * 1.18:
			_fingers[index] = slot
			_from[index] = at
			_dragged[index] = false
			_singing[index] = _sings(slot)
			if _singing[index]:
				used.emit(slot, Vector2.ZERO, false)
				return true
			if slot == 0:
				firing = true
				tapped = true
			elif slot == BattleSim.DODGE:
				used.emit(slot, move, false)
			return true
	if at.x < size.x * 0.5 and at.y > 110.0 and _stick_finger < 0:
		_stick_finger = index
		_stick_from = at
		return true
	return false


## The button works for as long as it is held, and is not aimed.
func _sings(slot: int) -> bool:
	var skill := _shown(slot)
	return skill != null and skill.trick == Skill.Trick.NOTE


## What is on the button; the one of a stolen role (Passives.ROLE) is there only while there is a role, or its note still sounds.
func _shown(slot: int) -> Skill:
	if slot == BattleSim.DODGE:
		return null
	if slot == BattleSim.ROLE and me.skill(slot) == null and me.playing and me.playing.trick == Skill.Trick.NOTE and me.note and _singing.get(_fingers.find_key(slot), true):
		return me.playing
	return me.skill(slot)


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
	elif _singing.get(index, false):
		let_go.emit()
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
	_draw_night()
	_draw_pain()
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
	for slot: int in 7:
		if slot != BattleSim.ROLE or _shown(slot):
			_draw_button(slot)


## Trick.NIGHT of a rival: a circle of sight around my hero; outside it is dark, but not black.
func _draw_night() -> void:
	if _night <= 0.0:
		return
	var at := view.camera.unproject_position(view.bodies[me.id].position + Vector3.UP * 0.5)
	var edge := view.camera.unproject_position(view.bodies[me.id].position + Vector3(BattleSim.NIGHT_SIGHT, 0.5, 0))
	var near := at.distance_to(edge) * lerpf(2.2, 1.0, _night)
	var rings: Array[Vector2] = [Vector2(near * 0.8, 0.0), Vector2(near * 1.15, 0.5), Vector2(near * 1.8, 0.8), Vector2(size.length() * 1.5, 0.84)]
	for r: int in rings.size() - 1:
		var inner := Color(0.03, 0.02, 0.09, rings[r].y * _night)
		var outer := Color(inner, rings[r + 1].y * _night)
		for i: int in 40:
			var a := Vector2.from_angle(TAU * i / 40.0)
			var b := Vector2.from_angle(TAU * (i + 1) / 40.0)
			draw_polygon(PackedVector2Array([at + a * rings[r].x, at + b * rings[r].x, at + b * rings[r + 1].x, at + a * rings[r + 1].x]), PackedColorArray([inner, inner, outer, outer]))


## Red at the edges only: the middle, where the fight is, stays clear.
func _draw_pain() -> void:
	if _pain <= 0.0:
		return
	var red := Color(1.0, 0.16, 0.14, 0.42 * _pain)
	var none := Color(red, 0.0)
	var deep := size.y * 0.16
	var box := Rect2(Vector2.ZERO, size)
	var inside := box.grow(-deep)
	var outer: Array[Vector2] = [box.position, Vector2(box.end.x, 0), box.end, Vector2(0, box.end.y)]
	var inner: Array[Vector2] = [inside.position, Vector2(inside.end.x, inside.position.y), inside.end, Vector2(inside.position.x, inside.end.y)]
	for i: int in 4:
		var j := (i + 1) % 4
		draw_polygon(PackedVector2Array([outer[i], outer[j], inner[j], inner[i]]), PackedColorArray([red, red, none, none]))


func _draw_bars() -> void:
	var wide := minf(size.x * 0.34, 440.0)
	for i: int in 2:
		var f := sim.fighters[i]
		var left := i == me.id
		var x := _free.x + 78.0 if left else size.x - _free.z - wide - (78.0 if touch or true else 0.0)
		x += sin(Time.get_ticks_msec() * 0.07) * _jolt[i] * _jolt[i] * 9.0
		var bar := Rect2(x, _free.y + 28.0, wide, 26.0)
		draw_rect(bar.grow(4), Color(UiTheme.NIGHT, 0.88))
		var part := f.part()
		var color := Color("#58e08a") if left else Color("#ff5a4e")
		for entry: Array in [[_ghost[i], Color("#fff0b0")], [part, color]]:
			var w: float = wide * entry[0]
			draw_rect(Rect2(x if left else x + wide - w, bar.position.y, w, bar.size.y), entry[1])
		if f.frozen > 0.0:  # this much will be gone if the ice melts
			var w := wide * minf(part, f.frozen / f.hero.health)
			draw_rect(Rect2(x + wide * part - w if left else x + wide * (1.0 - part), bar.position.y, w, bar.size.y), Color("#8fdcff"))
		if f.shield > 0.0:
			var w := wide * clampf(f.shield / f.hero.health, 0.0, 1.0)
			draw_rect(Rect2(x if left else x + wide - w, bar.position.y, w, 9.0), Color("#ffe39a"))
		var power := wide * f.charge / BattleSim.FULL
		draw_rect(Rect2(x, bar.end.y + 7.0, wide, 8.0), Color(UiTheme.NIGHT, 0.88))
		draw_rect(Rect2(x if left else x + wide - power, bar.end.y + 7.0, power, 8.0), UiTheme.GOLD if f.charge < 100.0 else Color("#fff4c8"))
		var words := "%s  %s" % [f.hero.title, f.hero.elements_text().to_lower()]
		_words(_title_font, Vector2(x, _free.y + 21.0), words, 24, f.hero.color(), wide, HORIZONTAL_ALIGNMENT_LEFT if left else HORIZONTAL_ALIGNMENT_RIGHT)
		_words(_font, Vector2(x, bar.position.y + 21.0), str(ceili(f.health)), 20, Color.WHITE, wide - 12.0 if not left else wide, HORIZONTAL_ALIGNMENT_CENTER)
	var seconds := ceili(maxf(0.0, sim.limit - sim.time))
	_words(_title_font, Vector2(size.x * 0.5 - 60.0, _free.y + 52.0), str(seconds), 50, UiTheme.RED if seconds <= 10 else UiTheme.TEXT, 120.0, HORIZONTAL_ALIGNMENT_CENTER)


func _draw_small_bar(f: BattleSim.Fighter) -> void:
	var at := view.camera.unproject_position(view.bodies[f.id].position + Vector3.UP * view.bodies[f.id].tall)
	var box := Rect2(at.x - 44.0, at.y - 6.0, 88.0, 9.0)
	draw_rect(box.grow(2), Color(UiTheme.NIGHT, 0.85))
	draw_rect(Rect2(box.position, Vector2(box.size.x * f.part(), box.size.y)), Color("#58e08a") if f.team == me.team else Color("#ff5a4e"))
	if f.frozen > 0.0:
		var cold := box.size.x * minf(f.part(), f.frozen / f.hero.health)
		draw_rect(Rect2(box.position.x + box.size.x * f.part() - cold, box.position.y, cold, box.size.y), Color("#8fdcff"))
	_draw_passive(f, box)
	var state := Lang.t("Strach!") if f.flee > 0.0 else Lang.t("Ogłuszenie") if f.stun > 0.0 else Lang.t("W korzeniach") if f.root > 0.0 else Lang.t("Poślizg!") if f.sliding else (Lang.t("Spowolnienie") if f.slow > 0.0 else "")
	if state:
		_words(_title_font, box.position + Vector2(-60, -7), state, 25, Color("#c89aff") if f.flee > 0.0 else UiTheme.GOLD if f.stun > 0.0 else (Color("#9fdcff") if f.slow > 0.0 or f.sliding else Color("#ff9a50")), box.size.x + 120.0, HORIZONTAL_ALIGNMENT_CENTER)


## What a passive has gathered: steam in the kettle (and how long the giant stays), or stolen seconds.
func _draw_passive(f: BattleSim.Fighter, box: Rect2) -> void:
	var at := box.position + Vector2(0, box.size.y + 4.0)
	if f.fear > 0.05 and sim.fighters.any(func(o: BattleSim.Fighter) -> bool: return o.team != f.team and o.has(Passives.Kind.FEAR)):  # full: the next hit scares
		var full := f.fear >= 1.0 and fmod(Time.get_ticks_msec() * 0.001, 0.3) < 0.15
		draw_rect(Rect2(at, Vector2(box.size.x, 6.0)).grow(2), Color(UiTheme.NIGHT, 0.85))
		draw_rect(Rect2(at, Vector2(box.size.x * f.fear, 6.0)), Color.WHITE if full else Color("#a45cff"))
		at.y += 11.0
	if f.has(Passives.Kind.KETTLE):
		var part := f.giant / Passives.GIANT_TIME if f.giant > 0.0 else f.pressure / BattleSim.FULL
		draw_rect(Rect2(at, Vector2(box.size.x, 6.0)).grow(2), Color(UiTheme.NIGHT, 0.85))
		draw_rect(Rect2(at, Vector2(box.size.x * part, 6.0)), Color("#ff8a2c") if f.giant > 0.0 else Color("#d8f0ea").lerp(Color("#ff8a2c"), part * part))
	elif f.has(Passives.Kind.FROZEN) and f.frozen_left > 0.0:  # time to break the ice
		draw_rect(Rect2(at, Vector2(box.size.x, 6.0)).grow(2), Color(UiTheme.NIGHT, 0.85))
		draw_rect(Rect2(at, Vector2(box.size.x * f.frozen_left / Passives.FROZEN_TIME, 6.0)), Color("#ff7a6a") if f.frozen_left < 1.2 else Color("#dff6ff"))
	elif f.has(Passives.Kind.COLOURS):  # the colour of the next skill is the big one; over the bar, or they would hide his face
		for i: int in 3:
			var spot := box.position + Vector2(box.size.x * 0.5 + (i - 1) * 20.0, -13.0)
			var next := i == f.colour
			draw_circle(spot, 8.5 if next else 5.5, Color(UiTheme.NIGHT, 0.85))
			draw_circle(spot, 6.5 if next else 3.5, Passives.TINTS[i] if next else Passives.TINTS[i].darkened(0.45))
	elif f.has(Passives.Kind.POCKET):
		for i: int in Passives.POCKET_MOST:
			var spot := at + Vector2(8.0 + i * 18.0, 5.0)
			draw_circle(spot, 6.5, Color(UiTheme.NIGHT, 0.85))
			draw_circle(spot, 4.5, Color("#ffd768") if i < f.stolen else Color(0.35, 0.32, 0.5))


func _draw_button(slot: int) -> void:
	var at := spot(slot)
	var r := radius(slot)
	var dodge := slot == BattleSim.DODGE
	var color := Color("#c8c0ff") if dodge else me.hero.color()
	var able := slot == 0 or sim.ready(me, slot)
	var held := slot in _fingers.values()
	draw_circle(at, r, Color(color.darkened(0.55) if able else Color("#1c1a33"), 0.82))
	var picture: Texture2D = null if dodge else _picture(_shown(slot).card)
	if picture:
		_draw_round(picture, at, r - 1.0, Color.WHITE if able else Color(0.42, 0.40, 0.55))
	if slot == 4:
		var part := me.charge / BattleSim.FULL
		draw_arc(at, r - 5.0, -PI * 0.5, -PI * 0.5 + TAU * part, 48, UiTheme.GOLD, 9.0, true)
		if able:
			var pulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.008)
			draw_arc(at, r + 6.0 + pulse * 5.0, 0, TAU, 48, Color(UiTheme.GOLD, 0.9 - pulse * 0.5), 5.0, true)
	if me.rush_slot == slot and able and slot > 0 and me.skill(slot) and me.skill(slot).trick == Skill.Trick.AGAIN:  # the second jump waits
		var pulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.016)
		draw_arc(at, r + 5.0 + pulse * 5.0, 0, TAU, 48, Color(Elements.COLORS[Elements.Kind.AIR], 1.0 - pulse * 0.4), 6.0, true)
	if me.has(Passives.Kind.COLOURS) and slot in [1, 2, 3]:  # all three wait in the same colour: the one used now gets it
		var tint := Passives.TINTS[me.colour]
		draw_arc(at, r + 7.0, 0, TAU, 48, Color(tint, 1.0 if able else 0.35), 6.0, true)
	if slot == BattleSim.ROLE:  # the frame of a mirror: points of silver and gold that turn
		var turn := Time.get_ticks_msec() * 0.0012
		for i: int in 8:
			var way := Vector2.from_angle(turn + i * TAU / 8.0)
			var side := way.orthogonal() * 9.0
			draw_colored_polygon(PackedVector2Array([at + way * (r + 15.0), at + way * (r + 3.0) + side, at + way * (r + 3.0) - side]), UiTheme.GOLD if i % 2 else Color("#eef3ff"))
	if me.note and _sings(slot):  # how long it has been held
		draw_arc(at, r + 8.0, 0, TAU, 48, Color(UiTheme.NIGHT, 0.8), 12.0, true)
		draw_arc(at, r + 8.0, -PI * 0.5, -PI * 0.5 + TAU * maxf(0.02, me.note.held), 48, Color("#3fe8dc").lerp(Color.WHITE, me.note.held * 0.6), 8.0, true)
	draw_arc(at, r, 0, TAU, 48, Color.WHITE if held else (color if able else Color("#4a4668")), 5.0 if held else 3.0, true)
	if picture == null:
		SkillSymbol.draw(self, _shown(slot), at, r * 0.5, Color.WHITE if able else Color(1, 1, 1, 0.35))
	var whole := BattleSim.DODGE_COOLDOWN if dodge else _shown(slot).cooldown
	var wait := me.waits[slot]
	if wait > 0.0 and whole > 1.0 and slot not in [4, BattleSim.ROLE]:
		var pie := PackedVector2Array([at])
		for i: int in 25:
			pie.append(at + Vector2.UP.rotated(-TAU * minf(wait / whole, 0.995) * i / 24.0) * (r - 3.0))
		draw_colored_polygon(pie, Color(0.03, 0.03, 0.1, 0.62))
		_words(_title_font, at + Vector2(-r, 12), "%.0f" % ceilf(wait), 34, Color.WHITE, r * 2.0, HORIZONTAL_ALIGNMENT_CENTER)
	if not touch:
		_words(_font, at + Vector2(-60, -r - (18.0 if slot == BattleSim.ROLE else 8.0)), Lang.t(KEYS[slot]), 18, UiTheme.SOFT, 120.0, HORIZONTAL_ALIGNMENT_CENTER)


func _picture(card: StringName) -> Texture2D:
	if card.is_empty():
		return null
	if not _pictures.has(card):
		_pictures[card] = CardView.art(card)
	return _pictures[card]


func _draw_round(picture: Texture2D, at: Vector2, r: float, color: Color) -> void:
	var points := PackedVector2Array()
	var uvs := PackedVector2Array()
	for i: int in 40:
		var way := Vector2.from_angle(TAU * i / 40.0)
		points.append(at + way * r)
		uvs.append(Vector2(0.5, 0.5) + way * 0.47)
	draw_colored_polygon(points, color, uvs, picture)


func _words(font: Font, at: Vector2, words: String, big: int, color: Color, wide: float, align: HorizontalAlignment) -> void:
	draw_string_outline(font, at, words, align, wide, big, 7, Color(UiTheme.NIGHT, color.a))
	draw_string(font, at, words, align, wide, big, color)
