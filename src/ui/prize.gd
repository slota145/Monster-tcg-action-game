class_name Prize
extends VBoxContainer
## A card just caught or given: turns over, says what changed and goes away by itself.

var _card: CardView
var _words: Label
var _fresh: bool


## `result` = Collection.scan() or Expedition.catch_card().
func _init(result: Dictionary) -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var card := Cards.get_card(result["id"])
	_card = CardView.new(card, 270.0)
	_card.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_card.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	if card.type == Cards.Type.HERO:
		_card.level = result["level"]
	add_child(_card)
	_words = UiTheme.title(words(result), 38)
	_words.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_words.add_theme_color_override("font_outline_color", UiTheme.NIGHT)
	_words.add_theme_constant_override("outline_size", 12)
	add_child(_words)
	_fresh = not (result["news"] as Array).is_empty()


func _ready() -> void:
	reset_size()
	position = Vector2((get_viewport_rect().size.x - size.x) * 0.5, 100.0)
	pivot_offset = size * 0.5
	if _fresh:  # a new card shows its back first
		_words.modulate.a = 0.0
		_words.create_tween().tween_property(_words, "modulate:a", 1.0, 0.25).set_delay(0.75)
		_card.turn_over(0.45)
	scale = Vector2.ONE * 0.2
	var tween := create_tween()
	tween.tween_property(self, "scale", Vector2.ONE, 0.35).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
	tween.tween_interval(2.5 if _fresh else 1.9)
	tween.tween_property(self, "modulate:a", 0.0, 0.3)
	tween.tween_callback(queue_free)


static func words(result: Dictionary) -> String:
	var news: Array = result["news"]
	if not news.is_empty():
		return Lang.t("Nowy bohater i %d %s!") % [news.size() - 1, Lang.t("karty") if news.size() < 6 else Lang.t("kart")] if Cards.get_card(result["id"]).type == Cards.Type.HERO and news.size() > 1 else Lang.t("Nowa karta!")
	if result["risen"]:
		return Lang.t("Poziom %d!") % result["level"]
	return Lang.t("Najwyższy poziom") if result["level"] >= Collection.TOP_LEVEL else Lang.t("Echo mocniejsze")
