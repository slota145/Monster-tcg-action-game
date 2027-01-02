class_name LandHud
extends Control
## What the player sees and touches on an expedition: joystick, lantern, bait, sneaking, signs above creatures.
## The lantern button: hold = it finds the nearest creature by itself, drag = aim by hand.

signal bait
signal quiet_changed

const STICK := 85.0
const LANTERN := 0
const BAIT := 1
const QUIET := 2

var sim: LandSim
var view: LandView
var touch := Settings.is_phone()
var active := true
var move := Vector2.ZERO
var shining := false
var aim := Vector2.ZERO
var _stick_finger := -1
var _stick_from := Vector2.ZERO
var _lantern_finger := -1
var _lantern_from := Vector2.ZERO
var _free := Vector4.ZERO


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_free = UiTheme.safe_margins(get_viewport())
	resized.connect(func() -> void: _free = UiTheme.safe_margins(get_viewport()))


func _process(_delta: float) -> void:
	queue_redraw()


func spot(button: int) -> Vector2:
	var corner := size - Vector2(_free.z, _free.w)
	if not touch:
		return Vector2(size.x * 0.5 + (button - 1) * 130.0, corner.y - 52.0)
	return corner - [Vector2(126, 126), Vector2(300, 88), Vector2(270, 236)][button]


func radius(button: int) -> float:
	return ([88.0, 58.0, 54.0] if touch else [46.0, 42.0, 42.0])[button]


var _said := ""
var _said_until := 0


## A short message in the middle of the top.
func say(words: String, seconds := 2.6) -> void:
	_said = words
	_said_until = Time.get_ticks_msec() + int(seconds * 1000.0)


func release_all() -> void:
	_stick_finger = -1
	_lantern_finger = -1
	move = Vector2.ZERO
	aim = Vector2.ZERO
	shining = false


## Fingers. Returns true when the touch was ours.
func finger(event: InputEvent) -> bool:
	if event is InputEventScreenTouch:
		var e := event as InputEventScreenTouch
		if e.pressed:
			return _press(e.index, e.position)
		if e.index == _stick_finger:
			_stick_finger = -1
			move = Vector2.ZERO
			return true
		if e.index == _lantern_finger:
			_lantern_finger = -1
			shining = false
			aim = Vector2.ZERO
			return true
	elif event is InputEventScreenDrag:
		var e := event as InputEventScreenDrag
		if e.index == _stick_finger:
			var pull := e.position - _stick_from
			if pull.length() > STICK:
				_stick_from = e.position - pull.normalized() * STICK
			move = pull.limit_length(STICK) / STICK
			move = move if move.length() > 0.15 else Vector2.ZERO
			return true
		if e.index == _lantern_finger:
			var pull := e.position - _lantern_from
			if pull.length() > 26.0:
				aim = pull.normalized()
			return true
	return false


func _press(index: int, at: Vector2) -> bool:
	touch = true
	if at.distance_to(spot(LANTERN)) < radius(LANTERN) * 1.15:
		_lantern_finger = index
		_lantern_from = at
		shining = true
		return true
	if at.distance_to(spot(BAIT)) < radius(BAIT) * 1.15:
		bait.emit()
		return true
	if at.distance_to(spot(QUIET)) < radius(QUIET) * 1.15:
		quiet_changed.emit()
		return true
	if at.x < size.x * 0.5 and at.y > 110.0 and _stick_finger < 0:
		_stick_finger = index
		_stick_from = at
		return true
	return false


func _draw() -> void:
	if sim == null or not active:
		return
	_draw_hint()
	_draw_said()
	_draw_clock()
	if sim is CyndraSim:
		_draw_breath(sim as CyndraSim)
	if sim is NerethSim:
		_draw_tide(sim as NerethSim)
	if sim is KingdomSim:
		_draw_home()
	for parcel: Vector2 in sim.parcels:
		_draw_lost(parcel, false)
	if sim.track.is_finite():
		_draw_lost(sim.track, true)
	for c: LandSim.Creature in sim.creatures:
		if c.here():
			_draw_creature(c)
	if touch:
		var at := _stick_from if _stick_finger >= 0 else Vector2(_free.x + 175.0, size.y - _free.w - 165.0)
		draw_circle(at, STICK + 14.0, Color(0.08, 0.07, 0.18, 0.38))
		draw_arc(at, STICK + 14.0, 0, TAU, 40, Color(UiTheme.SOFT, 0.5), 3.0, true)
		draw_circle(at + move * STICK, 38.0, Color(UiTheme.SOFT, 0.8 if _stick_finger >= 0 else 0.4))
	_draw_buttons()


func _screen(at: Vector2, up: float) -> Vector2:
	return view.camera.unproject_position(LandView.to_3d(at, up))


func _draw_creature(c: LandSim.Creature) -> void:
	if c.card == &"morvane" and c.running:  # where he is now, everybody has to find out alone
		return
	var color := Cards.get_card(c.card).color()
	var at := _screen(c.at, 2.9 if not c.wisp else 2.1)
	if c.card == &"mirello":  # which one he is, everybody has to see for themselves
		at = _screen(sim.stage.middle, 0.3)
	var box := Rect2(46.0, 110.0, size.x - 92.0, size.y - 156.0)
	if not Rect2(Vector2.ZERO, size).grow(-20.0).has_point(at):  # an echo calls from behind the edge of the screen
		var way := (at - box.get_center()).normalized()
		var edge := _edge(box, way)
		var side := way.orthogonal()
		draw_circle(edge, 17.0, Color(UiTheme.NIGHT, 0.7))
		draw_colored_polygon([edge + way * 15.0, edge - way * 7.0 + side * 10.0, edge - way * 7.0 - side * 10.0], color)
		return
	if c.progress > 0.0:
		draw_arc(at, 23.0, 0, TAU, 32, Color(UiTheme.NIGHT, 0.85), 11.0, true)
		draw_arc(at, 23.0, -PI * 0.5, -PI * 0.5 + TAU * c.progress, 32, UiTheme.GOLD, 7.0, true)
	var words := ""
	var tint := UiTheme.TEXT
	match c.mood:
		LandSim.Mood.FLEE: words = "!"
		LandSim.Mood.EAT: words = "mniam"
		LandSim.Mood.HIDE, LandSim.Mood.AWAKE: words = Lang.t("zamknięte")
		_:
			if c.card == &"glazomir":
				words = "z" + "z".repeat(1 + int(sim.time * 1.5) % 3)
			elif c.card == &"velmo":
				words = Lang.t("przyłapany") if c.dazzled > 0.0 else ""
			elif c.card == &"rootusk":
				words = Lang.t("kręci mu się w głowie") if c.dazzled > 0.0 else "!" if c.aiming > 0.0 or c.charge else ""
			elif c.card == &"umbrelle":
				words = Lang.t("a cień?") if c.lit and not sim.shines_on(c.shade) else ""
			elif c.card == &"basalda":
				words = Lang.t("za zimno") if c.heat <= LandSim.GOOD.x else Lang.t("zaraz wykipi!") if c.heat >= LandSim.GOOD.y else ""
			elif c.card == &"rimvald":
				words = Lang.t("za daleko") if c.lit and not sim.open(c) else ""
			elif c.card == &"glimra":
				words = Lang.t("ładne…") if c.colours == 1 else Lang.t("jeszcze jeden kolor!") if c.colours == 2 else Lang.t("nuda") if c.colours == 0 and c.lit else ""
			elif c.card == &"tarkana":
				words = Lang.t("błyśnij!") if c.aiming > 0.0 and c.aiming < LandSim.BLINK else Lang.t("czekaj…") if c.aiming > 0.0 else Lang.t("ha!") if c.dazzled > 0.0 else ""
			elif c.card == &"ossandra":
				words = "%d / %d" % [c.row, LandSim.STEPS] if sim.dance.is_finite() else ""
			elif c.card == &"benthra":
				words = Lang.t("słuchaj…") if c.tune > 0.0 and not c.listens else Lang.t("powtórz światłem!") if c.listens and c.answer <= 0.0 else Lang.t("trzymaj…") if c.answer > 0.0 else ""
			elif c.card == &"aurelin" and c.row < c.order.size():
				var wants := c.order[c.row]
				words = [Lang.t("zielony!"), Lang.t("niebieski!"), Lang.t("fioletowy!")][wants]
				tint = Passives.TINTS[wants]
			elif c.card == &"morvane":
				words = "!" if not c.lit and c.at.distance_to(sim.at) < 4.0 else ""
			elif c.card == &"mirello":
				match sim.stage.act:
					LandSim.Act.BOW: words = Lang.t("to ja!")
					LandSim.Act.CHANGE: words = Lang.t("patrz uważnie…")
					LandSim.Act.GUESS: words = Lang.t("no, który?")
					LandSim.Act.END: words = Lang.t("brawo!") if sim.stage.picked == 0 else Lang.t("pudło!")
			elif c.card == &"carmesine":
				words = "" if c.running else Lang.t("zgaś to!") if sim.light_on and c.at.distance_to(sim.at) < LandSim.REACH + 2.0 else Lang.t("smacznego…") if c.at.distance_to(sim.at) < LandSim.TABLE else Lang.t("zapraszam…")
			elif c.card == &"tidara":
				words = Lang.t("gotowi?") if c.aiming > 0.0 else Lang.t("na falę!") if c.running and not sim.on_wake(sim.at) else Lang.t("juhu!") if c.running else Lang.t("kto szybszy?")
			elif c.card in [&"zgliszcz", &"kettlo"]:
				words = "" if c.willing else "?"
	if words in ["!", Lang.t("zamknięte"), Lang.t("zaraz wykipi!"), Lang.t("błyśnij!"), Lang.t("zgaś to!"), Lang.t("na falę!")]:
		tint = UiTheme.RED
	if words:
		_words(UiTheme.TITLE_FONT, at + Vector2(-160, 9 if c.progress <= 0.0 else -34), words, 30, tint, 320.0)
	if c.card == &"basalda":  # the heat of the cauldron, and where it should be
		var gauge := Rect2(at.x - 80.0, at.y + 32.0, 160.0, 16.0)
		draw_rect(gauge.grow(3), Color(UiTheme.NIGHT, 0.88))
		draw_rect(Rect2(gauge.position.x + gauge.size.x * LandSim.GOOD.x, gauge.position.y, gauge.size.x * (LandSim.GOOD.y - LandSim.GOOD.x), gauge.size.y), Color("#3fae62"))
		draw_rect(Rect2(gauge.position.x + gauge.size.x * LandSim.GOOD.y, gauge.position.y, gauge.size.x * (1.0 - LandSim.GOOD.y), gauge.size.y), Color("#c23a24"))
		var mark := Vector2(gauge.position.x + gauge.size.x * c.heat, gauge.position.y)
		draw_rect(Rect2(mark.x - 3.0, mark.y - 5.0, 6.0, gauge.size.y + 10.0), Color.WHITE if LandSim.cooks(c) else Color("#ffd060"))
	if c.alert > 0.02 and c.mood in [LandSim.Mood.CALM, LandSim.Mood.EAT]:  # how close it is to being scared
		var bar := Rect2(at.x - 36.0, at.y + 32.0, 72.0, 8.0)
		draw_rect(bar.grow(2), Color(UiTheme.NIGHT, 0.85))
		draw_rect(Rect2(bar.position, Vector2(bar.size.x * c.alert, bar.size.y)), Color("#ffd060").lerp(Color("#ff4a3c"), c.alert))


func _edge(box: Rect2, way: Vector2) -> Vector2:
	var at := box.get_center() + way * minf((box.size.x * 0.5) / maxf(absf(way.x), 0.01), (box.size.y * 0.5) / maxf(absf(way.y), 0.01))
	var clock := Vector2(_free.x + 34.0, _free.y + 112.0)
	if sim is KingdomSim and at.distance_to(clock) < 56.0:  # not over the clock of the lava or the sea
		at.y = clock.y + 56.0
	return at


## Behind the edge of the screen: a small parcel, or a puff of steam, on that side.
func _draw_lost(spot_of: Vector2, steam: bool) -> void:
	var at := _screen(spot_of, 0.8)
	if Rect2(Vector2.ZERO, size).grow(-20.0).has_point(at):
		return
	var box := Rect2(46.0, 110.0, size.x - 92.0, size.y - 156.0)
	var edge := _edge(box, (at - box.get_center()).normalized())
	draw_circle(edge, 17.0, Color(UiTheme.NIGHT, 0.7))
	if steam:
		for puff: Vector3 in [Vector3(-5, 4, 6), Vector3(5, 4, 6), Vector3(0, -4, 7)]:
			draw_circle(edge + Vector2(puff.x, puff.y), puff.z, Color("#d8f0ea"))
		return
	draw_rect(Rect2(edge - Vector2(9, 7), Vector2(18, 15)), Color("#e0b070"))
	draw_line(edge + Vector2(0, -7), edge + Vector2(0, 8), Color("#6a4020"), 3.0)
	draw_line(edge + Vector2(-9, 0), edge + Vector2(9, 0), Color("#6a4020"), 3.0)


func _draw_said() -> void:
	var left := _said_until - Time.get_ticks_msec()
	if _said and left > 0:
		_words(UiTheme.TITLE_FONT, Vector2(0, _free.y + 128.0), _said, 34, Color(UiTheme.GOLD, minf(1.0, left / 400.0)), size.x)


## Fulmi does not like to wait.
func _draw_clock() -> void:
	if sim.clock <= 0.0 or sim.carried >= LandSim.PARCELS:
		return
	var at := Vector2(size.x - _free.z - 64.0, _free.y + 62.0)
	var part := sim.clock / LandSim.DELIVERY
	var color := UiTheme.RED if part < 0.3 else UiTheme.GOLD
	draw_circle(at, 46.0, Color(UiTheme.NIGHT, 0.8))
	draw_arc(at, 40.0, -PI * 0.5, -PI * 0.5 + TAU * part, 40, color, 8.0, true)
	_words(UiTheme.TITLE_FONT, at + Vector2(-46, 11), str(ceili(sim.clock)), 32, color, 92.0)
	_words(UiTheme.TEXT_FONT, at + Vector2(-46, 72), "%d / %d" % [sim.carried, LandSim.PARCELS], 22, UiTheme.TEXT, 92.0)


## The breath of the lava: a drop that is full of fire or dark, and how long it stays so.
func _draw_breath(land: CyndraSim) -> void:
	var at := Vector2(_free.x + 34.0, _free.y + 112.0)
	var part := land.breath / (CyndraSim.COLD if land.cold else CyndraSim.FLOWS)
	var late := land.cold and land.breath < CyndraSim.WARNS
	var color := Color("#8fd0ff") if land.cold and not late else Color("#ff7a2c")
	draw_circle(at, 34.0, Color(UiTheme.NIGHT, 0.8))
	draw_arc(at, 29.0, -PI * 0.5, -PI * 0.5 + TAU * part, 40, color if not late or int(land.time * 6.0) % 2 == 0 else UiTheme.RED, 7.0, true)
	draw_colored_polygon([at + Vector2(0, -19), at + Vector2(11, 2), at + Vector2(8, 11), at + Vector2(0, 15), at + Vector2(-8, 11), at + Vector2(-11, 2)], Color("#4a3a44") if land.cold else Color("#ff8a2a"))
	if not land.cold:
		draw_colored_polygon([at + Vector2(0, -5), at + Vector2(5, 5), at + Vector2(0, 11), at + Vector2(-5, 5)], Color("#ffe08a"))


## The sea: a glass that fills and empties, and how long it stays so.
func _draw_tide(land: NerethSim) -> void:
	var at := Vector2(_free.x + 34.0, _free.y + 112.0)
	var still := land.tide in [NerethSim.Tide.LOW, NerethSim.Tide.HIGH]
	var late := land.tide == NerethSim.Tide.LOW and land.wait < NerethSim.WARNS
	var color := UiTheme.RED if late and int(land.time * 6.0) % 2 == 0 else Color("#5ae0e0") if land.tide in [NerethSim.Tide.HIGH, NerethSim.Tide.RISES] else Color("#e8cf9a")
	draw_circle(at, 34.0, Color(UiTheme.NIGHT, 0.8))
	draw_arc(at, 29.0, -PI * 0.5, -PI * 0.5 + TAU * (land.wait / (NerethSim.DRY if land.tide == NerethSim.Tide.LOW else NerethSim.FULL) if still else 1.0), 40, color, 7.0, true)
	var top := lerpf(13.0, -9.0, land.full)
	var water := PackedVector2Array()
	for i: int in 13:  # from one side of the glass to the other, over the waves
		var x := lerpf(-1.0, 1.0, i / 12.0) * sqrt(maxf(0.0, 22.0 * 22.0 - top * top))
		water.append(at + Vector2(x, top + 2.0 * sin(x * 0.45 + land.time * 3.0)))
	for i: int in range(1, 12):
		var from := asin(clampf(top / 22.0, -1.0, 1.0))
		water.append(at + Vector2.from_angle(lerpf(from, PI - from, i / 12.0)) * 22.0)
	draw_colored_polygon(water, Color("#2aa8b8"))
	if not still:  # which way it goes
		var up := -1.0 if land.tide == NerethSim.Tide.RISES else 1.0
		draw_polyline([at + Vector2(-8, -4 * up), at + Vector2(0, 5 * up), at + Vector2(8, -4 * up)], UiTheme.TEXT, 4.0, true)


## In a big land one has to know where the ladder is.
func _draw_home() -> void:
	var at := _screen(sim.ladder, 0.8)
	if Rect2(Vector2.ZERO, size).grow(-20.0).has_point(at):
		return
	var box := Rect2(46.0, 110.0, size.x - 92.0, size.y - 156.0)
	var edge := _edge(box, (at - box.get_center()).normalized())
	draw_circle(edge, 17.0, Color(UiTheme.NIGHT, 0.7))
	for x: float in [-6.0, 6.0]:
		draw_line(edge + Vector2(x, -11), edge + Vector2(x, 11), UiTheme.SOFT, 3.0)
	for y: float in [-6.0, 0.0, 6.0]:
		draw_line(edge + Vector2(-6, y), edge + Vector2(6, y), UiTheme.SOFT, 3.0)


## The name of the nearest creature and what is known about it.
func _draw_hint() -> void:
	var near := sim.nearest(13.0)
	var thing := sim.thing_near()
	if thing and (near == null or float(thing["far"]) < near.at.distance_to(sim.at)) and (near == null or near.progress <= 0.0):
		_hint(Lang.t(thing["title"]), Lang.t(thing["words"]), thing["color"])
		return
	if near == null:
		return
	var card := Cards.get_card(near.card)
	var words := Lang.t(LandSim.HINTS[near.card]) if not near.wisp else Lang.t("Echo umiejętności. Ucieka przed światłem, więc idź za nim.")
	if near.willing and near.card in [&"zgliszcz", &"kettlo"]:
		words = Lang.t("Pokonany i pogodzony z losem. Świeć!")
	_hint(card.title, words, card.color())


func _hint(title: String, words: String, color: Color) -> void:
	var wide := minf(size.x - 420.0, 860.0)
	var at := Vector2((size.x - wide) * 0.5, _free.y)
	draw_rect(Rect2(at, Vector2(wide, 74)), Color(UiTheme.NIGHT, 0.72))
	_words(UiTheme.TITLE_FONT, at + Vector2(0, 31), title, 30, color, wide)
	var big := 21
	while big > 14 and UiTheme.TEXT_FONT.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, big).x > wide - 20.0:
		big -= 1
	_words(UiTheme.TEXT_FONT, at + Vector2(0, 60), words, big, UiTheme.TEXT, wide)


func _draw_buttons() -> void:
	for button: int in 3:
		var at := spot(button)
		var r := radius(button)
		var on: bool = [sim.light_on, false, sim.quiet][button]
		var able: bool = [not sim.spent, sim.baits_left > 0, true][button]
		var color: Color = [UiTheme.GOLD, Color("#ff9fb0"), Color("#9fb4ff")][button]
		draw_circle(at, r, Color(color.darkened(0.25 if on else 0.62) if able else Color("#1c1a33"), 0.84))
		draw_arc(at, r, 0, TAU, 48, Color.WHITE if on else color, 5.0 if on else 3.0, true)
		var ink := Color.WHITE if able else Color(1, 1, 1, 0.35)
		var k := r * 0.42
		match button:
			LANTERN:
				var part := sim.energy / LandSim.ENERGY
				draw_arc(at, r - 7.0, -PI * 0.5, -PI * 0.5 + TAU * part, 48, UiTheme.RED if sim.spent or part < LandSim.RELIGHT else UiTheme.GOLD, 8.0, true)
				draw_arc(at + Vector2(0, -k * 0.75), k * 0.42, PI, TAU, 14, ink, 4.0, true)
				draw_colored_polygon([at + Vector2(-k * 0.6, -k * 0.6), at + Vector2(k * 0.6, -k * 0.6), at + Vector2(k * 0.8, k * 0.9), at + Vector2(-k * 0.8, k * 0.9)], ink)
				draw_colored_polygon([at + Vector2(0, -k * 0.35), at + Vector2(k * 0.32, k * 0.25), at + Vector2(0, k * 0.65), at + Vector2(-k * 0.32, k * 0.25)], Color("#ff8a2a"))
			BAIT:
				draw_circle(at + Vector2(-k * 0.35, k * 0.25), k * 0.5, ink)
				draw_circle(at + Vector2(k * 0.45, k * 0.4), k * 0.42, ink)
				draw_polyline([at + Vector2(-k * 0.35, -k * 0.1), at + Vector2(k * 0.15, -k * 0.9), at + Vector2(k * 0.45, 0)], ink, 4.0, true)
				_words(UiTheme.TITLE_FONT, at + Vector2(r * 0.25, r * 0.95), str(sim.baits_left), 30, UiTheme.TEXT, r)
			QUIET:
				draw_colored_polygon([at + Vector2(-k * 0.9, k * 0.5), at + Vector2(-k * 0.5, -k * 0.5), at + Vector2(0, -k * 0.1), at + Vector2(k, k * 0.2), at + Vector2(k, k * 0.5)], ink)
				_words(UiTheme.TEXT_FONT, at + Vector2(-r, r * 0.72), Lang.t("CICHO"), 17, ink, r * 2.0)
		if not touch:
			_words(UiTheme.TEXT_FONT, at + Vector2(-60, -r - 8.0), [Lang.t("LPM"), "E", "SHIFT"][button], 18, UiTheme.SOFT, 120.0)


func _words(font: Font, at: Vector2, words: String, big: int, color: Color, wide: float) -> void:
	draw_string_outline(font, at, words, HORIZONTAL_ALIGNMENT_CENTER, wide, big, 7, Color(UiTheme.NIGHT, color.a))
	draw_string(font, at, words, HORIZONTAL_ALIGNMENT_CENTER, wide, big, color)
