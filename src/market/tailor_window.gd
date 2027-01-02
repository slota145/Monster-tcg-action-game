class_name TailorWindow
extends WindowPanel
## Master Igiełka: coats and flames of the lantern. Only looks, no power; here the player may also change who they are.

var _purse := UiTheme.label("", 24, UiTheme.GOLD)
var _about := UiTheme.label(Lang.t("„Światło światłem, ale ten płaszcz... No, zobaczmy.”"), 20, UiTheme.SOFT)
var _picture := TextureRect.new()
var _buy := UiTheme.button(Lang.t("Tak wyglądasz teraz"), true)
var _swatches: Array[Button] = []
var _coat: StringName
var _flame: StringName
var _who: StringName
var _people: Array[Button] = []


func _init() -> void:
	super(Lang.t("Pracownia Mistrza Igiełki"), 900.0)
	_coat = StringName(str(Session.game["coat"]))
	_flame = StringName(str(Session.game["flame"]))
	_who = Trade.keeper(Session.game)
	body.add_child(_purse)
	var sides := HBoxContainer.new()
	sides.add_theme_constant_override("separation", 26)
	body.add_child(sides)
	_picture.custom_minimum_size = Vector2(250, 270)
	_picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	var left := VBoxContainer.new()
	left.add_theme_constant_override("separation", 10)
	sides.add_child(left)
	left.add_child(_picture)
	var people := HBoxContainer.new()
	people.add_theme_constant_override("separation", 8)
	left.add_child(people)
	for who: StringName in Trade.KEEPERS:
		var b := UiTheme.button(Trade.keeper_title(who))
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.add_theme_font_size_override("font_size", 20)
		b.pressed.connect(be.bind(who))
		b.draw.connect(func() -> void:
			if who == _who:
				b.draw_rect(Rect2(Vector2(3, 3), b.size - Vector2(6, 6)), UiTheme.GOLD, false, 3.0))
		_people.append(b)
		people.add_child(b)
	var lists := VBoxContainer.new()
	lists.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sides.add_child(lists)
	for coats: bool in [true, false]:
		lists.add_child(UiTheme.label(Lang.t("Płaszcz") if coats else Lang.t("Płomień latarni"), 22, UiTheme.SOFT))
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 8)
		lists.add_child(row)
		for one: Trade.Look in Trade.looks(coats):
			var b := UiTheme.button("")
			b.custom_minimum_size = Vector2(76, 80)
			b.tooltip_text = one.title
			b.set_meta("look", one.id)
			b.pressed.connect(pick.bind(one.id))
			b.draw.connect(_draw_swatch.bind(b, one))
			_swatches.append(b)
			row.add_child(b)
	_about.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_about.custom_minimum_size.y = 28.0
	lists.add_child(_about)
	_buy.pressed.connect(buy)
	body.add_child(_buy)
	add_back()
	_show()


func _draw_swatch(b: Button, one: Trade.Look) -> void:
	var middle := b.size * 0.5
	var owned := Trade.has_look(Session.game, one.id)
	if one.coat:
		b.draw_colored_polygon([middle + Vector2(-9, -26), middle + Vector2(9, -26), middle + Vector2(23, 15), middle + Vector2(-23, 15)], one.color)
	else:
		b.draw_colored_polygon([middle + Vector2(0, -28), middle + Vector2(15, 0), middle + Vector2(0, 15), middle + Vector2(-15, 0)], one.color)
	var words := "" if owned else "?" if one.price == Trade.FOUND else str(one.price)
	b.draw_string_outline(UiTheme.TEXT_FONT, Vector2(0, b.size.y - 6.0), words, HORIZONTAL_ALIGNMENT_CENTER, b.size.x, 19, 6, UiTheme.NIGHT)
	b.draw_string(UiTheme.TEXT_FONT, Vector2(0, b.size.y - 6.0), words, HORIZONTAL_ALIGNMENT_CENTER, b.size.x, 19, UiTheme.GOLD)
	if one.id == _coat or one.id == _flame:
		b.draw_rect(Rect2(Vector2(4, 4), b.size - Vector2(8, 8)), UiTheme.GOLD, false, 4.0)


## Tries a look on; it costs nothing until it is taken.
func pick(id: StringName) -> void:
	var one := Trade.look(id)
	if one.coat:
		_coat = id
	else:
		_flame = id
	_about.text = one.title if one.price != Trade.FOUND or Trade.has_look(Session.game, id) else Lang.t("%s: tego nie uszyję. Szukaj w krainie: %s.") % [one.title, Lands.get_land(Lands.FLAMES.find_key(id)).title]
	_show()


func be(who: StringName) -> void:
	_who = who
	_show()


func cost() -> int:
	var sum := 0
	for id: StringName in [_coat, _flame]:
		if not Trade.has_look(Session.game, id):
			sum += maxi(0, Trade.look(id).price)
	return sum


func _show() -> void:
	_purse.text = Lang.t("Masz iskierek: %d") % Trade.sparks(Session.game)
	_picture.texture = HeroPortrait.get_keeper(Trade.look(_coat).color, Trade.look(_flame).color, _who)
	var same := String(_coat) == str(Session.game["coat"]) and String(_flame) == str(Session.game["flame"]) and _who == Trade.keeper(Session.game)
	var short := cost() - Trade.sparks(Session.game)
	var found := [_coat, _flame].all(func(id: StringName) -> bool: return Trade.has_look(Session.game, id) or Trade.look(id).price != Trade.FOUND)
	_buy.disabled = same or short > 0 or not found
	_buy.text = Lang.t("Tego się nie kupi") if not found else Lang.t("Tak wyglądasz teraz") if same else (Lang.t("Brakuje iskierek: %d") % short if short > 0 else (Lang.t("Biorę za %d") % cost() if cost() else Lang.t("Zakładam")))
	for b: Button in _swatches + _people:
		b.queue_redraw()


func buy() -> void:
	if _buy.disabled:
		return
	var paid := cost() > 0
	Trade.wear(Session.game, _coat)
	Trade.wear(Session.game, _flame)
	Session.game["keeper"] = String(_who)
	Session.save()
	UiSound.play("coins" if paid else "swing")
	_about.text = Lang.t("„Leży jak ulał. Wiem, bo sam lałem.”")
	_show()
