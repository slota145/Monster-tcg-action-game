class_name CardView
extends Button
## A card as an object to look at and tap: a painted frame of its element, small flames for rarity. The picture is assets/cards/<id>.jpg (or .png) when it exists
## (prompts: docs/KARTY_PROMPTY.md); until then heroes show their model and skills their sign.

const SHAPE := Vector2(150, 210)
## Painted frames, assets/cards/frames/<name>.png (tools/make_cards.py).
const FRAMES: Dictionary[Elements.Kind, String] = {
	Elements.Kind.NONE: "neutralna", Elements.Kind.FIRE: "ogien", Elements.Kind.WATER: "woda", Elements.Kind.EARTH: "ziemia",
	Elements.Kind.AIR: "powietrze", Elements.Kind.LIGHT: "swiatlo", Elements.Kind.DARK: "ciemnosc",
}
## The part of a hero's picture shown on the card.
const NEARER: Dictionary[StringName, Rect2] = {
	&"iskrak": Rect2(0.17, 0.0, 0.74, 0.74), &"glazomir": Rect2(0.12, 0.09, 0.76, 0.76), &"szkwalia": Rect2(0.05, 0.07, 0.7, 0.7),
	&"perlosz": Rect2(0.07, 0.04, 0.82, 0.82), &"switka": Rect2(0.12, 0.03, 0.76, 0.76), &"zgliszcz": Rect2(0.15, 0.0, 0.66, 0.66),
	&"velmo": Rect2(0.19, 0.04, 0.68, 0.68), &"fulmi": Rect2(0.12, 0.03, 0.78, 0.78), &"kettlo": Rect2(0.08, 0.02, 0.86, 0.86),
	&"rootusk": Rect2(0.1, 0.06, 0.86, 0.86), &"umbrelle": Rect2(0.2, 0.0, 0.66, 0.66), &"basalda": Rect2(0.1, 0.0, 0.84, 0.84), &"rimvald": Rect2(0.14, 0.0, 0.72, 0.72),
	&"glimra": Rect2(0.16, 0.04, 0.7, 0.7),
	&"tarkana": Rect2(0.16, 0.02, 0.7, 0.7), &"sirrok": Rect2(0.14, 0.02, 0.72, 0.72), &"ossandra": Rect2(0.17, 0.02, 0.66, 0.66),
	&"benthra": Rect2(0.17, 0.02, 0.7, 0.7), &"aurelin": Rect2(0.17, 0.02, 0.66, 0.66), &"morvane": Rect2(0.17, 0.02, 0.7, 0.7),
	&"mirello": Rect2(0.13, 0.03, 0.72, 0.72), &"carmesine": Rect2(0.15, 0.02, 0.72, 0.72), &"tidara": Rect2(0.12, 0.02, 0.78, 0.78),
}
## The picture of a frame is bigger than the card, because ornaments stick out.
const FRAME_BOX := Rect2(-6.7, -3.94, 163.4, 217.88)

const BACK := preload("res://assets/cards/parts/back.png")
const FLAME := preload("res://assets/cards/parts/flame.png")

var card: Cards.Card
var face_down := false:
	set(value):
		face_down = value
		queue_redraw()
var chosen := false:
	set(value):
		chosen = value
		queue_redraw()
## Already used in the match, or not for this place.
var dimmed := false:
	set(value):
		dimmed = value
		queue_redraw()
## Level of a hero; 0 = not shown.
var level := 0:
	set(value):
		level = value
		queue_redraw()
## Words on an empty place.
var empty_text := ""
## The part of the picture that is shown (0-1): nearer, so that a hero can be recognised on a small card.
var part := Rect2(0, 0, 1, 1)
var _art: Texture2D
var _frame: Texture2D
## Of the second element.
var _other_frame: Texture2D
## Of the elements, in their order; kept here, because drawing does not keep a picture alive.
var _signs: Array[Texture2D] = []


func _init(shown: Cards.Card, height := 210.0) -> void:
	card = shown
	if card:
		part = NEARER.get(card.id, part)
	custom_minimum_size = SHAPE * (height / SHAPE.y)
	size_flags_vertical = Control.SIZE_SHRINK_CENTER
	focus_mode = Control.FOCUS_NONE
	mouse_filter = Control.MOUSE_FILTER_PASS  # a list can still be scrolled by a finger on a card
	for state: String in ["normal", "hover", "pressed", "focus", "disabled", "hover_pressed"]:
		add_theme_stylebox_override(state, StyleBoxEmpty.new())
	pressed.connect(UiSound.tap)


func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	if card:
		_frame = frame(card.elements[0])
		_other_frame = frame(card.elements[-1]) if card.elements.size() > 1 else null
		for element: Elements.Kind in card.elements:
			_signs.append(sign_of(element) if element != Elements.Kind.NONE else null)
		_art = art(card.id)
		if _art == null and card.type == Cards.Type.HERO:
			_art = HeroPortrait.get_picture(card.id)


static func art(id: StringName) -> Texture2D:
	for ending: String in [".jpg", ".png"]:
		var path := "res://assets/cards/%s%s" % [id, ending]
		if ResourceLoader.exists(path):
			return load(path)
	return null


static func frame(element: Elements.Kind) -> Texture2D:
	return load("res://assets/cards/frames/%s.png" % FRAMES[element])


## Turns a card lying face down.
func turn_over(wait := 0.0) -> void:
	face_down = true
	disabled = true
	pivot_offset = custom_minimum_size * 0.5
	var tween := create_tween()
	tween.tween_interval(wait)
	tween.tween_callback(UiSound.play.bind("throw"))
	tween.tween_property(self, "scale:x", 0.0, 0.16).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_SINE)
	tween.tween_callback(func() -> void: face_down = false)
	tween.tween_property(self, "scale:x", 1.0, 0.22).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
	tween.tween_callback(func() -> void: disabled = false)


func _draw() -> void:
	var k := size.y / SHAPE.y
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE * k)
	var whole := Rect2(Vector2.ZERO, SHAPE)
	if card == null:
		_shape(whole.grow(-2), 16.0, Color(UiTheme.NIGHT, 0.75))
		_edge(whole.grow(-3), 16.0, UiTheme.GOLD if chosen else UiTheme.LINE, 3.0)
		_text(empty_text, Vector2(0, 112), 20, UiTheme.SOFT)
		return
	if face_down:
		draw_texture_rect(BACK, whole, false)
		return
	self_modulate = Color(0.36, 0.33, 0.46) if dimmed else Color.WHITE
	if chosen:
		_shape(Rect2(Vector2.ZERO, SHAPE).grow(5), 18.0, UiTheme.GOLD)
	var window := Rect2(12, 12, 126, 131)
	var second := Elements.COLORS[card.elements[-1]]
	draw_rect(window, second.darkened(0.8))
	for i: int in 4:  # a light behind a sign or a model
		draw_circle(window.get_center(), 60.0 - i * 14.0, Color(second, 0.13))
	if _art:
		var piece := Rect2(part.position * _art.get_size(), part.size * _art.get_size()) if art(card.id) else Rect2(Vector2.ZERO, _art.get_size())
		var side := minf(piece.size.x / window.size.x, piece.size.y / window.size.y)
		draw_texture_rect_region(_art, window, Rect2(piece.position + Vector2((piece.size.x - window.size.x * side) * 0.5, 0), window.size * side))
	elif card.skill:
		SkillSymbol.draw(self, card.skill, window.get_center(), 34.0, Color.WHITE)
	draw_texture_rect(_frame, FRAME_BOX, false)
	if _other_frame:  # the first frame flows into the second one
		var left := FRAME_BOX.position.x
		var steps: Array[float] = [0.38, 0.62, 1.0]
		for i: int in 2:
			var a := steps[i]
			var b := steps[i + 1]
			var points := PackedVector2Array()
			var uvs := PackedVector2Array([Vector2(a, 0), Vector2(b, 0), Vector2(b, 1), Vector2(a, 1)])
			for uv: Vector2 in uvs:
				points.append(Vector2(left, FRAME_BOX.position.y) + uv * FRAME_BOX.size)
			var from_color := Color(1, 1, 1, float(i))
			draw_polygon(points, PackedColorArray([from_color, Color.WHITE, Color.WHITE, from_color]), uvs, _other_frame)
	var big := 22
	while big > 12 and UiTheme.TITLE_FONT.get_string_size(card.title, HORIZONTAL_ALIGNMENT_LEFT, -1, big).x > 122.0:
		big -= 1
	_text(card.title, Vector2(0, 169), big, Color.WHITE, UiTheme.TITLE_FONT)
	_text(Lang.t(Cards.TYPE_NAMES[card.type]) + ("  •  " + Heroes.get_hero(card.owner).title if card.owner else ""), Vector2(0, 183), 13, UiTheme.SOFT)
	# flames of rarity, signs of elements and the level
	var flames := card.rarity + 1
	for i: int in flames:
		_flame(Vector2(SHAPE.x * 0.5 + (i - (flames - 1) * 0.5) * 15.0, 199.5), 6.2)
	for i: int in card.elements.size():
		if card.elements[i] != Elements.Kind.NONE:
			_gem(Vector2(20 + i * 24, 21), card.elements[i], _signs[i])
	if level:
		var at := Vector2(SHAPE.x - 24, 24)
		draw_circle(at, 15.5, UiTheme.NIGHT)
		draw_arc(at, 14.0, 0, TAU, 24, UiTheme.GOLD, 2.5, true)
		_write(UiTheme.TITLE_FONT, at + Vector2(-15, 8), str(level), 30.0, 23, UiTheme.GOLD)


static func _corners(box: Rect2, cut: float) -> PackedVector2Array:
	var a := box.position
	var b := box.end
	return PackedVector2Array([Vector2(a.x + cut, a.y), Vector2(b.x - cut, a.y), Vector2(b.x, a.y + cut), Vector2(b.x, b.y - cut),
		Vector2(b.x - cut, b.y), Vector2(a.x + cut, b.y), Vector2(a.x, b.y - cut), Vector2(a.x, a.y + cut)])


func _shape(box: Rect2, cut: float, color: Color, low := Color.TRANSPARENT) -> void:
	var points := _corners(box, cut)
	var colors := PackedColorArray()
	for p: Vector2 in points:
		colors.append(color if low == Color.TRANSPARENT else color.lerp(low, (p.y - box.position.y) / box.size.y))
	draw_polygon(points, colors)


func _edge(box: Rect2, cut: float, color: Color, width: float) -> void:
	var points := _corners(box, cut)
	points.append(points[0])
	draw_polyline(points, color, width, true)


func _text(words: String, at: Vector2, big: int, color: Color, font: Font = UiTheme.TEXT_FONT) -> void:
	_write(font, at, words, SHAPE.x, big, color)


## Letters in their real size; scaled ones would be blurred on big cards.
func _write(font: Font, at: Vector2, words: String, wide: float, big: int, color: Color) -> void:
	var k := size.y / SHAPE.y
	draw_set_transform(Vector2.ZERO)
	draw_string(font, at * k, words, HORIZONTAL_ALIGNMENT_CENTER, wide * k, maxi(1, roundi(big * k)), color)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE * k)


func _flame(at: Vector2, r: float) -> void:
	draw_texture_rect(FLAME, Rect2(at.x - r * 1.0, at.y - r * 1.4, r * 2.0, r * 2.8), false)


## A sign, so color is not the only difference between elements.
func _gem(at: Vector2, element: Elements.Kind, sign_picture: Texture2D) -> void:
	draw_circle(at, 13.5, UiTheme.NIGHT)
	draw_arc(at, 12.7, 0, TAU, 24, Elements.COLORS[element], 1.6, true)
	draw_texture_rect(sign_picture, Rect2(at - Vector2.ONE * 10.5, Vector2.ONE * 21.0), false, Elements.COLORS[element].lightened(0.15))


static func sign_of(element: Elements.Kind) -> Texture2D:
	return load("res://assets/cards/parts/sign_%s.png" % FRAMES[element])
