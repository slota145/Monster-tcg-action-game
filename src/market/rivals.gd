class_name Rivals
extends RefCounted
## People of the market who fight in the arena. Everyone has a team of their own, so one can prepare for it, and
## four stages, each harder; a stage won for the first time gives a star. In the save: "stars" = {rival: 0-4}.

const STAGES := 4
const STAGE_NAMES: Array[String] = ["Rozgrzewka", "Pojedynek", "Na serio", "Mistrzowsko"]
## Sparks for a star, by stage.
const STAR_PAY: Array[int] = [30, 60, 100, 160]
const CHAMPION: StringName = &"oktawia"


class Rival:
	extends RefCounted
	var id: StringName
	var title: String:
		get: return Lang.t(title)
	var says: String:
		get: return Lang.t(says)
	## After the match: when they won, and when they lost.
	var wins: String:
		get: return Lang.t(wins)
	var loses: String:
		get: return Lang.t(loses)
	var team: Array[StringName] = []
	func _init(name_id: StringName, name_text: String, heroes: Array[StringName], before: String, won: String, lost: String) -> void:
		id = name_id
		title = name_text
		team = heroes
		says = before
		wins = won
		loses = lost


static var _all: Array[Rival] = []


static func all() -> Array[Rival]:
	if _all.is_empty():
		_all = [
			Rival.new(&"szprot", "Kapitan Szprot", [&"perlosz", &"szkwalia", &"iskrak"], "Mewy mówią, że przegrasz. A mewy wiedzą wszystko.",
				"I co? Mewy miały rację. Jak zwykle.", "Zmieniam mewy. Te są zepsute."),
			Rival.new(&"cesia", "Cesia od Lamp", [&"switka", &"iskrak", &"perlosz"], "Tylko nie zgaś mi latarni, dobrze?",
				"Ojej, wygrałam? Przepraszam! Znaczy: hura!", "Ładnie świecisz. Pożyczysz mi trochę?"),
			Rival.new(&"mruk", "Stary Mruk", [&"glazomir", &"zgliszcz", &"perlosz"], "Hm.", "Hm!", "Hm..."),
			Rival.new(&"pyl", "Profesor Pył", [&"zgliszcz", &"switka", &"glazomir"], "Według obliczeń wygram. Obliczenia robiłem wczoraj, po obiedzie.",
				"Zgadza się co do przecinka.", "Błąd pomiaru. To przez ten obiad."),
			Rival.new(&"trach", "Bliźniaki Trach", [&"szkwalia", &"glazomir", &"iskrak"], "Jesteśmy dwoje, ale walczymy na zmianę!",
				"Wygrałam! Nie, to ja wygrałem!", "To była jego kolej! Nie, jej!"),
			Rival.new(&"jagna", "Jagna Podpałka", [&"iskrak", &"szkwalia", &"zgliszcz"], "Nie martw się, brwi odrastają.",
				"Mówiłam, że będzie gorąco!", "Uff, aż mi grzywka zgasła."),
			Rival.new(CHAMPION, "Mistrzyni Oktawia", [&"switka", &"zgliszcz", &"szkwalia"], "Przegrałam raz w życiu. To był wtorek.",
				"Wróć, gdy będziesz gotowy na więcej. Albo gotowa. Byle nie we wtorek.", "Który dziś jest? ...Wiedziałam."),
		]
	return _all


static func get_rival(id: StringName) -> Rival:
	for one: Rival in all():
		if one.id == id:
			return one
	return null


static func prepare(game: Dictionary) -> void:
	var old: Dictionary = game["stars"] if game.get("stars") is Dictionary else {}
	var now := {}
	for one: Rival in all():
		var count: Variant = old.get(String(one.id), 0)
		now[String(one.id)] = clampi(int(count), 0, STAGES) if count is int or count is float else 0
	game["stars"] = now


static func stars(game: Dictionary, id: StringName) -> int:
	return int((game.get("stars", {}) as Dictionary).get(String(id), 0))


static func all_stars(game: Dictionary) -> int:
	var sum := 0
	for one: Rival in all():
		sum += stars(game, one.id)
	return sum


## The champion waits for those who beat everybody else once.
static func is_open(game: Dictionary, id: StringName) -> bool:
	return id != CHAMPION or all().all(func(one: Rival) -> bool: return one.id == CHAMPION or stars(game, one.id) > 0)


static func open_ones(game: Dictionary) -> Array[Rival]:
	return all().filter(func(one: Rival) -> bool: return is_open(game, one.id))


## The highest stage (0-3) that can be played now.
static func top_stage(game: Dictionary, id: StringName) -> int:
	return mini(stars(game, id), STAGES - 1)


static func ai_level(id: StringName, stage: int) -> BattleAi.Level:
	return mini(stage + (1 if id == CHAMPION else 0), BattleAi.Level.HARD) as BattleAi.Level


## Heroes of a rival get stronger only in the last stages, when the player's have grown as well.
static func hero_level(id: StringName, stage: int) -> int:
	return ([1, 2, 3, 5] if id == CHAMPION else [1, 1, 2, 4])[stage]


## Gives a star for a stage won for the first time. Returns true for a new one.
static func beaten(game: Dictionary, id: StringName, stage: int) -> bool:
	if stage != stars(game, id) or stage >= STAGES:
		return false
	game["stars"][String(id)] = stage + 1
	return true
