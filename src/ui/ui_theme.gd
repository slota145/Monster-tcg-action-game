class_name UiTheme
extends RefCounted
## The look of the interface, made in code: night violet panels, lantern gold for what matters.

const NIGHT := Color("#14132b")
const PANEL := Color("#1d1b3df2")
const LINE := Color("#4a4580")
const GOLD := Color("#ffb449")
const TEXT := Color("#f4ecff")
const SOFT := Color("#b8b0dc")
const RED := Color("#ff7a6b")
const TITLE_FONT := preload("res://assets/fonts/Grenze_700Bold.ttf")
const TEXT_FONT := preload("res://assets/fonts/AlegreyaSans_700Bold.ttf")
## Fingers need at least this much.
const TOUCH := 64.0

static var _theme: Theme


static func theme() -> Theme:
	if _theme:
		return _theme
	_theme = Theme.new()
	_theme.default_font = TEXT_FONT
	_theme.default_font_size = 24
	_theme.set_color("font_color", "Label", TEXT)
	_theme.set_stylebox("panel", "PanelContainer", box(PANEL, LINE, 2, 20, Vector2(28, 24)))
	for state: String in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color", "font_hover_pressed_color"]:
		_theme.set_color(state, "Button", TEXT)
		_theme.set_color(state, "Gold", NIGHT)
	_theme.set_color("font_disabled_color", "Button", Color(TEXT, 0.35))
	_theme.set_stylebox("normal", "Button", box(Color("#29265aee"), LINE, 2, 14, Vector2(22, 10)))
	_theme.set_stylebox("hover", "Button", box(Color("#37337a"), GOLD, 2, 14, Vector2(22, 10)))
	_theme.set_stylebox("pressed", "Button", box(Color("#4a3f86"), GOLD, 3, 14, Vector2(22, 10)))
	_theme.set_stylebox("disabled", "Button", box(Color("#1c1a3acc"), Color(LINE, 0.4), 2, 14, Vector2(22, 10)))
	var focus := box(Color.TRANSPARENT, GOLD, 3, 14, Vector2(22, 10))
	focus.draw_center = false
	_theme.set_stylebox("focus", "Button", focus)
	_theme.set_type_variation("Gold", "Button")
	_theme.set_stylebox("normal", "Gold", box(GOLD, Color("#ffe0a0"), 2, 14, Vector2(22, 10)))
	_theme.set_stylebox("hover", "Gold", box(Color("#ffc873"), Color.WHITE, 2, 14, Vector2(22, 10)))
	_theme.set_stylebox("pressed", "Gold", box(Color("#e0912a"), Color.WHITE, 2, 14, Vector2(22, 10)))
	_theme.set_stylebox("normal", "LineEdit", box(Color("#100f26"), LINE, 2, 12, Vector2(18, 12)))
	_theme.set_stylebox("focus", "LineEdit", box(Color("#100f26"), GOLD, 2, 12, Vector2(18, 12)))
	_theme.set_color("font_color", "LineEdit", TEXT)
	_theme.set_color("font_placeholder_color", "LineEdit", Color(SOFT, 0.6))
	_theme.set_stylebox("slider", "HSlider", box(Color("#100f26"), LINE, 1, 6, Vector2(0, 6)))
	_theme.set_stylebox("grabber_area", "HSlider", box(GOLD, GOLD, 0, 6, Vector2(0, 6)))
	_theme.set_stylebox("grabber_area_highlight", "HSlider", box(Color("#ffc873"), GOLD, 0, 6, Vector2(0, 6)))
	for icon: String in ["grabber", "grabber_highlight"]:
		_theme.set_icon(icon, "HSlider", _knob())
	return _theme


static func box(fill: Color, edge: Color, width: int, round_by: int, inside: Vector2) -> StyleBoxFlat:
	var b := StyleBoxFlat.new()
	b.bg_color = fill
	b.border_color = edge
	b.set_border_width_all(width)
	b.set_corner_radius_all(round_by)
	b.content_margin_left = inside.x
	b.content_margin_right = inside.x
	b.content_margin_top = inside.y
	b.content_margin_bottom = inside.y
	return b


static func button(text: String, gold := false) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size.y = TOUCH
	if gold:
		b.theme_type_variation = "Gold"
	b.pressed.connect(UiSound.tap)
	return b


static func label(text: String, size := 24, color := TEXT) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	return l


static func title(text: String, size: int) -> Label:
	var l := label(text, size, GOLD)
	l.add_theme_font_override("font", TITLE_FONT)
	l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.55))
	l.add_theme_constant_override("shadow_offset_y", 4)
	return l


## Room to keep free at the edges (cameras and round corners of phones): left, top, right, bottom.
static func safe_margins(viewport: Viewport) -> Vector4:
	var out := Vector4(24, 20, 24, 20)
	if not Settings.is_phone():
		return out
	var screen := Vector2(DisplayServer.screen_get_size())
	var safe := Rect2(DisplayServer.get_display_safe_area())
	if screen.x <= 0.0 or safe.size.x <= 0.0:
		return out
	var k := viewport.get_visible_rect().size / screen
	return Vector4(maxf(out.x, safe.position.x * k.x + 8.0), maxf(out.y, safe.position.y * k.y + 8.0),
		maxf(out.z, (screen.x - safe.end.x) * k.x + 8.0), maxf(out.w, (screen.y - safe.end.y) * k.y + 8.0))


static func _knob() -> Texture2D:
	var image := Image.create_empty(36, 36, false, Image.FORMAT_RGBA8)
	for y: int in 36:
		for x: int in 36:
			var d := Vector2(x - 17.5, y - 17.5).length()
			image.set_pixel(x, y, Color(TEXT if d < 12.0 else GOLD, clampf(17.0 - d, 0.0, 1.0)))
	return ImageTexture.create_from_image(image)
