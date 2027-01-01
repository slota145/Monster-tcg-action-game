class_name Lang
extends RefCounted
## The language of the game. Texts in the code are Polish and go through Lang.t(); for other languages they are keys
## of lang/<code>.po. Cards, heroes, rivals and so on translate their own titles, so nobody else has to think of it.
## tests/test_lang.gd finds texts that were forgotten.

const NAMES: Dictionary[String, String] = {"pl": "Polski", "en": "English"}
const SOURCE := "pl"

static var code := SOURCE
static var _words: Translation


static func use(language: String) -> void:
	code = language if NAMES.has(language) else SOURCE
	_words = load("res://lang/%s.po" % code) if code != SOURCE else null


## Before the player has chosen: as the phone or computer speaks.
static func of_device() -> String:
	return SOURCE if OS.get_locale_language() == SOURCE else "en"


static func t(text: String) -> String:
	if _words == null or text.is_empty():
		return text
	var found := String(_words.get_message(text))
	return found if found else text


static func number(value: float) -> String:
	var text := ("%.1f" % value).trim_suffix(".0")
	return text.replace(".", ",") if code == SOURCE else text
