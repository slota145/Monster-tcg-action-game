extends Node
## The game being played (autoload "Session"): counts its time and saves it by itself every minute,
## when the app goes to the background and when it closes.

signal saved(ok: bool)

const AUTOSAVE_SECONDS := 60.0
const MENU := "res://scenes/main_menu.tscn"
const MARKET := "res://scenes/market.tscn"
const BATTLE := "res://scenes/battle.tscn"
const VERSUS := "res://scenes/versus.tscn"
const LAND := "res://scenes/land.tscn"
const CARDS := "res://scenes/cards.tscn"

## {} in the menu.
var game: Dictionary = {}
var _since_save := 0.0


func _ready() -> void:
	Settings.prepare()


func _process(delta: float) -> void:
	if game.is_empty():
		return
	game["seconds"] = float(game["seconds"]) + delta
	_since_save += delta
	if _since_save >= AUTOSAVE_SECONDS:
		save()


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST or what == NOTIFICATION_APPLICATION_PAUSED:
		save()


func start_new(player: String, who := Trade.KEEPERS[0]) -> bool:
	game = SaveFiles.new_game(player)
	game["keeper"] = String(who)
	_prepare()
	if save():
		return true
	game = {}
	return false


func open(id: String) -> bool:
	game = SaveFiles.read(id)
	if not game.is_empty():
		_prepare()
	_since_save = 0.0
	return not game.is_empty()


## Fills in what older saves do not have.
func _prepare() -> void:
	Collection.prepare(game)
	Rivals.prepare(game)
	Trade.prepare(game)
	Errands.prepare(game)
	Strangers.prepare(game)
	Lands.prepare(game)


func save() -> bool:
	if game.is_empty():
		return true
	_since_save = 0.0
	var ok := SaveFiles.write(game) == OK
	saved.emit(ok)
	return ok


func enter_market() -> void:
	get_tree().change_scene_to_file(MARKET)


## Saves and goes back to the menu; stays in the game when saving failed.
func leave() -> bool:
	if not save():
		return false
	game = {}
	get_tree().change_scene_to_file(MENU)
	return true
