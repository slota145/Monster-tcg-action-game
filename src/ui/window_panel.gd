class_name WindowPanel
extends Control
## A window in the middle of the screen with a title and a way back. Children fill `body`.

signal closed

var body := VBoxContainer.new()
var _panel := PanelContainer.new()


func _init(title_text: String, width := 720.0) -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	theme = UiTheme.theme()
	var shade := ColorRect.new()
	shade.color = Color(0.03, 0.03, 0.09, 0.62)
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(shade)
	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(center)
	_panel.custom_minimum_size.x = width
	center.add_child(_panel)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 18)
	_panel.add_child(column)
	column.add_child(UiTheme.title(title_text, 44))
	body.add_theme_constant_override("separation", 14)
	column.add_child(body)


func add_back(text := Lang.t("Wróć")) -> Button:
	var b := UiTheme.button(text)
	b.pressed.connect(close)
	body.add_child(b)
	return b


func close() -> void:
	closed.emit()
	queue_free()
