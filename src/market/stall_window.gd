class_name StallWindow
extends WindowPanel
## Fela's stall: three cards for sparks.

var _purse := UiTheme.label("", 24, UiTheme.GOLD)
var _row := HBoxContainer.new()
var _about := UiTheme.label("", 20, UiTheme.SOFT)
var _buy := UiTheme.button(Lang.t("Wybierz kartę"), true)
var _picked: StringName


func _init() -> void:
	super(Lang.t("Stragan Feli"), 860.0)
	body.add_child(_purse)
	_row.alignment = BoxContainer.ALIGNMENT_CENTER
	_row.add_theme_constant_override("separation", 30)
	body.add_child(_row)
	_about.custom_minimum_size.y = 76.0
	_about.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	body.add_child(_about)
	_buy.pressed.connect(buy)
	body.add_child(_buy)
	add_back()
	_fill(Lang.t("„Świeże, prosto z wora! Nowy towar mam po każdej wyprawie i po każdym meczu.”"))


func _fill(words: String) -> void:
	_picked = &""
	_purse.text = Lang.t("Masz iskierek: %d") % Trade.sparks(Session.game)
	_about.text = words
	for old: Node in _row.get_children():
		_row.remove_child(old)
		old.queue_free()
	var goods := Trade.stall(Session.game)
	for id: StringName in goods:
		var box := VBoxContainer.new()
		var view := CardView.new(Cards.get_card(id), 250.0)
		view.pressed.connect(pick.bind(id))
		box.add_child(view)
		var cost := UiTheme.label(str(Trade.price(id)), 28, UiTheme.GOLD if Trade.price(id) <= Trade.sparks(Session.game) else UiTheme.RED)
		cost.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		box.add_child(cost)
		_row.add_child(box)
	_buy.disabled = true
	_buy.text = Lang.t("Wybierz kartę")
	_buy.visible = not goods.is_empty()
	if goods.is_empty():
		var left := Collection.missing(Session.game, [Cards.Type.SKILL, Cards.Type.ULTIMATE, Cards.Type.WEAPON])
		_about.text = Lang.t("„Wszystko wyprzedane! Zajrzyj po wyprawie albo po meczu.”") if not left.is_empty() else Lang.t("„Masz już wszystko, co miałam. Powinnam Ci dać etat!”")


func pick(id: StringName) -> void:
	_picked = id
	for view: Node in _row.find_children("*", "CardView", true, false):
		(view as CardView).chosen = (view as CardView).card.id == id
	_about.text = Cards.details(Cards.get_card(id))
	var short := Trade.price(id) - Trade.sparks(Session.game)
	_buy.disabled = short > 0
	_buy.text = Lang.t("Kupuję za %d") % Trade.price(id) if short <= 0 else Lang.t("Brakuje iskierek: %d") % short


func buy() -> void:
	if Trade.buy_card(Session.game, _picked):
		var title := Cards.get_card(_picked).title
		Session.save()
		UiSound.play("coins")
		_fill(Lang.t("„%s! Dobry wybór. Załóż ją w „Moich kartach”.”") % title)
