class_name CardView
extends Button
## A card as an object to look at and tap. The shape is a lantern window: cut corners, a light behind the
## picture, small flames for rarity. The picture is assets/cards/<id>.jpg (or .png) when it exists
## (prompts: docs/KARTY_PROMPTY.md); until then heroes show their model and skills their sign.

const SHAPE := Vector2(150, 210)
## Painted frames, assets/cards/frames/<name>.png (tools/make_cards.py); an element without one is drawn in code.
const FRAMES: Dictionary[Elements.Kind, String] = {
	Elements.Kind.NONE: "neutralna", Elements.Kind.FIRE: "ogien", Elements.Kind.WATER: "woda", Elements.Kind.EARTH: "ziemia",
	Elements.Kind.AIR: "powietrze", Elements.Kind.LIGHT: "swiatlo", Elements.Kind.DARK: "ciemnosc",
}
## The part of a hero's picture shown on the card.
const NEARER: Dictionary[StringName, Rect2] = {&"iskrak": Rect2(0.17, 0.0, 0.74, 0.74)}
## The picture of a frame is bigger than the card, because ornaments stick out.
const FRAME_BOX := Rect2(-6.7, -3.94, 163.4, 217.88)

var card: Cards.Card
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
	var path := "res://assets/cards/frames/%s.png" % FRAMES[element]
	return load(path) if ResourceLoader.exists(path) else null


func _draw() -> void:
	var k := size.y / SHAPE.y
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE * k)
	var whole := Rect2(Vector2.ZERO, SHAPE)
	if card == null:
		_shape(whole.grow(-2), 16.0, Color(UiTheme.NIGHT, 0.75))
		_edge(whole.grow(-3), 16.0, UiTheme.GOLD if chosen else UiTheme.LINE, 3.0)
		_text(empty_text, Vector2(0, 112), 20, UiTheme.SOFT)
		return
	if _frame:
		_draw_painted()
		return
	var color := card.color()
	var second := Elements.COLORS[card.elements[-1]]
	if chosen:
		_shape(whole.grow(4), 20.0, UiTheme.GOLD)
	_shape(whole, 16.0, color.darkened(0.45), second.darkened(0.6))
	var window := Rect2(9, 9, SHAPE.x - 18, 140)
	_shape(window, 12.0, color.darkened(0.15), second.darkened(0.72))
	var middle := window.get_center()
	for i: int in 3:  # the light behind the picture
		draw_circle(middle, 62.0 - i * 16.0, Color(second.lightened(0.3), 0.10))
	if _art:
		var from := _art.get_size()
		var side := minf(from.x / window.size.x, from.y / window.size.y)
		var part := Rect2((from - window.size * side) * 0.5, window.size * side)
		draw_texture_rect_region(_art, window.grow(-2), part)
	elif card.skill:
		SkillSymbol.draw(self, card.skill, middle, 34.0, Color.WHITE)
	elif card.type == Cards.Type.WEAPON:
		_weapon(middle)
	_edge(window, 12.0, color.lightened(0.15), 2.0)
	_shape(Rect2(4, 146, SHAPE.x - 8, 44), 10.0, Color(UiTheme.NIGHT, 0.94))
	var big := 20
	while big > 12 and UiTheme.TITLE_FONT.get_string_size(card.title, HORIZONTAL_ALIGNMENT_LEFT, -1, big).x > SHAPE.x - 16:
		big -= 1
	_text(card.title, Vector2(0, 166), big, Color.WHITE, UiTheme.TITLE_FONT)
	_text(Cards.TYPE_NAMES[card.type], Vector2(0, 183), 13, UiTheme.SOFT)
	_marks(201.0)
	_edge(whole.grow(-1), 16.0, UiTheme.GOLD if chosen else color, 3.0)
	if dimmed:
		_shape(whole, 16.0, Color(0.04, 0.03, 0.10, 0.68))


func _draw_painted() -> void:
	self_modulate = Color(0.36, 0.33, 0.46) if dimmed else Color.WHITE
	if chosen:
		_shape(Rect2(Vector2.ZERO, SHAPE).grow(5), 18.0, UiTheme.GOLD)
	var window := Rect2(12, 12, 126, 131)
	var second := Elements.COLORS[card.elements[-1]]
	draw_rect(window, second.darkened(0.8))
	if _art:
		var piece := Rect2(part.position * _art.get_size(), part.size * _art.get_size()) if art(card.id) else Rect2(Vector2.ZERO, _art.get_size())
		var side := minf(piece.size.x / window.size.x, piece.size.y / window.size.y)
		draw_texture_rect_region(_art, window, Rect2(piece.position + Vector2((piece.size.x - window.size.x * side) * 0.5, 0), window.size * side))
	else:
		for i: int in 4:
			draw_circle(window.get_center(), 60.0 - i * 14.0, Color(second, 0.13))
		if card.skill:
			SkillSymbol.draw(self, card.skill, window.get_center(), 34.0, Color.WHITE)
		elif card.type == Cards.Type.WEAPON:
			_weapon(window.get_center())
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
	_text(Cards.TYPE_NAMES[card.type], Vector2(0, 183), 13, UiTheme.SOFT)
	_marks(199.0)


## Flames of rarity, signs of elements and the level.
func _marks(low: float) -> void:
	var flames := card.rarity + 1
	for i: int in flames:
		_flame(Vector2(SHAPE.x * 0.5 + (i - (flames - 1) * 0.5) * 15.0, low), 5.5)
	for i: int in card.elements.size():
		if card.elements[i] != Elements.Kind.NONE:
			_gem(Vector2(21 + i * 23, 21), card.elements[i])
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
	draw_colored_polygon([at + Vector2(0, -r * 1.4), at + Vector2(r * 0.8, r * 0.2), at + Vector2(0, r), at + Vector2(-r * 0.8, r * 0.2)], UiTheme.GOLD)


func _gem(at: Vector2, element: Elements.Kind) -> void:
	draw_circle(at, 12.5, UiTheme.NIGHT)
	draw_circle(at, 10.0, Elements.COLORS[element])
	draw_element(self, at, 6.0, element)


## A small sign of an element, so color is not the only difference.
static func draw_element(on: CanvasItem, at: Vector2, r: float, element: Elements.Kind) -> void:
	var dark := Color(UiTheme.NIGHT, 0.9)
	match element:
		Elements.Kind.FIRE:
			on.draw_colored_polygon([at + Vector2(0, -r), at + Vector2(r * 0.7, r * 0.8), at + Vector2(-r * 0.7, r * 0.8)], dark)
		Elements.Kind.WATER:
			on.draw_circle(at + Vector2(0, r * 0.25), r * 0.62, dark)
			on.draw_colored_polygon([at + Vector2(0, -r), at + Vector2(r * 0.5, 0), at + Vector2(-r * 0.5, 0)], dark)
		Elements.Kind.EARTH:
			on.draw_rect(Rect2(at - Vector2.ONE * r * 0.65, Vector2.ONE * r * 1.3), dark)
		Elements.Kind.AIR:
			for i: int in 2:
				on.draw_arc(at + Vector2(0, (i - 0.5) * r), r * 0.75, PI, TAU, 10, dark, 2.0, true)
		Elements.Kind.LIGHT:
			for i: int in 4:
				var way := Vector2.UP.rotated(i * PI / 4.0) * r
				on.draw_line(at - way, at + way, dark, 1.6, true)
		Elements.Kind.DARK:
			on.draw_circle(at, r * 0.85, dark)
			on.draw_circle(at + Vector2(r * 0.4, -r * 0.2), r * 0.62, Elements.COLORS[element])


func _weapon(at: Vector2) -> void:
	var white := Color.WHITE
	match card.id:
		&"widly_mgiel":
			draw_line(at + Vector2(0, 42), at + Vector2(0, -8), white, 6.0, true)
			for x: float in [-18.0, 18.0]:
				draw_polyline([at + Vector2(0, 2), at + Vector2(x, -8), at + Vector2(x, -40)], white, 6.0, true)
		&"mlot_dzwonnika":
			draw_line(at + Vector2(0, 42), at + Vector2(0, -20), white, 7.0, true)
			draw_colored_polygon([at + Vector2(-32, -8), at + Vector2(-22, -40), at + Vector2(22, -40), at + Vector2(32, -8)], white)
		_:
			for i: int in 3:
				draw_line(at + Vector2((i - 1) * 16 - 10, 34), at + Vector2((i - 1) * 16 + 10, -36), white, 4.0, true)
