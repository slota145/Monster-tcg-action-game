class_name Heroes
extends RefCounted
## The heroes. Their skills are cards (src/cards/cards.gd); a hero has only the basic attack of their own.


class Hero:
	extends RefCounted
	var id: StringName
	## As written in _make_all(); `title` and `about` are in the language of the player.
	var title_key: String
	var about_key: String
	var title: String:
		get: return Lang.t(title_key)
	var about: String:
		get: return Lang.t(about_key)
	var elements: Array[Elements.Kind]
	var health: float
	var speed: float
	## Distance the AI likes to keep.
	var likes: float
	var basic: Skill
	## The set a hero comes with: 3 skills and an ultimate.
	var own: Array[StringName]
	## Grows with scans (Collection.level).
	var level := 1
	## Ready for a fight: 0 = basic attack, 1-3 = skills, 4 = ultimate.
	var skills: Array[Skill] = []

	func color() -> Color:
		return Elements.COLORS[elements[0]]

	func elements_text() -> String:
		return " + ".join(elements.map(func(e: Elements.Kind) -> String: return Elements.title(e)))


## Each level above the first adds this part of health and of the power of skills.
const LEVEL_HEALTH := 0.02
const LEVEL_POWER := 0.0125

const IDS: Array[StringName] = [&"iskrak", &"glazomir", &"szkwalia", &"perlosz", &"switka", &"zgliszcz"]

static var _made: Dictionary[StringName, Hero] = {}


## The hero with their own set.
static func get_hero(id: StringName) -> Hero:
	if _made.is_empty():
		_make_all()
		for one: StringName in IDS:
			var hero := _made[one]
			hero.skills = [hero.basic]
			for card: StringName in hero.own:
				hero.skills.append(Cards.get_card(card).skill)
	return _made[id]


## The hero with cards chosen by a player: 3 skills, an ultimate and a weapon (or &"").
static func with_cards(id: StringName, cards: Array[StringName], weapon: StringName, level := 1) -> Hero:
	var from := get_hero(id)
	var hero := Hero.new()
	for value: String in ["id", "title_key", "about_key", "elements", "health", "speed", "likes", "basic", "own"]:
		hero.set(value, from.get(value))
	hero.skills = [Cards.arm(from.basic, Cards.get_card(weapon))]
	for card: StringName in cards:
		hero.skills.append(Cards.get_card(card).skill)
	hero.level = level
	if level > 1:
		hero.health *= 1.0 + LEVEL_HEALTH * (level - 1)
		for i: int in hero.skills.size():
			hero.skills[i] = hero.skills[i].copy()
			for what: StringName in Skill.POWER:
				hero.skills[i].set(what, hero.skills[i].get(what) * (1.0 + LEVEL_POWER * (level - 1)))
	return hero


static func _add(id: StringName, title: String, about: String, elements: Array[Elements.Kind], health: float, speed: float, likes: float,
		own: Array[StringName], basic: Dictionary) -> void:
	var hero := Hero.new()
	hero.id = id
	hero.title_key = title
	hero.about_key = about
	hero.elements = elements
	hero.health = health
	hero.speed = speed
	hero.likes = likes
	hero.own = own
	hero.basic = Skill.make(basic)
	hero.basic.element = elements[0]
	_made[id] = hero


static func _make_all() -> void:
	var e := Elements.Kind
	var k := Skill.Kind
	_add(&"iskrak", "Ignik", "Strzelec. Pali z daleka, ale nie lubi tłoku.", [e.FIRE], 2420.0, 6.2, 6.5,
		[&"ogniste_piora", &"slup_zaru", &"skok_plomienia", &"upadek_slonca"],
		{"title": "Iskra", "about": "Szybki pocisk", "kind": k.SHOT, "damage": 48.0, "cooldown": 0.5, "windup": 0.08, "reach": 9.0, "speed": 17.0})
	_add(&"glazomir", "Boldrum", "Mur z charakterem. Wolny, twardy, z bliska straszny.", [e.EARTH], 2740.0, 5.5, 1.8,
		[&"toczacy_glaz", &"skorupa", &"wstrzas", &"gniew_gory"],
		{"title": "Kamienna pięść", "about": "Szeroki zamach", "kind": k.SLASH, "damage": 66.0, "cooldown": 0.7, "windup": 0.12, "reach": 2.9, "spread": 120.0, "knock": 2.0})
	_add(&"szkwalia", "Squalia", "Wichrowa bestia. Wpada, tnie i już jej nie ma.", [e.AIR], 2400.0, 7.1, 4.5,
		[&"podmuch", &"szarza_wichru", &"wir", &"oko_cyklonu"],
		{"title": "Sierp wiatru", "about": "Bardzo szybki, krótki pocisk", "kind": k.SHOT, "damage": 38.0, "cooldown": 0.4, "windup": 0.05, "reach": 6.5, "speed": 20.0, "radius": 0.45})
	_add(&"perlosz", "Perlok", "Pancerny krab o miękkim sercu. Przyciąga, topi i sam się łata.", [e.WATER], 2450.0, 5.8, 4.8,
		[&"harpun_fali", &"gejzer", &"perlowa_luska", &"wielka_fala"],
		{"title": "Bąbel", "about": "Duży, niezbyt szybki pocisk", "kind": k.SHOT, "damage": 50.0, "cooldown": 0.62, "windup": 0.1, "reach": 7.0, "speed": 16.0, "radius": 0.6})
	_add(&"switka", "Lumoth", "Ćma, która zjadła latarnię. Krucha, ale razi z bardzo daleka.", [e.LIGHT], 2080.0, 6.6, 7.0,
		[&"promien_switu", &"odlamki_blasku", &"cieply_blask", &"tysiac_switow"],
		{"title": "Pyłek światła", "about": "Bardzo daleki pocisk", "kind": k.SHOT, "damage": 40.0, "cooldown": 0.46, "windup": 0.07, "reach": 10.5, "speed": 19.0, "radius": 0.35})
	_add(&"zgliszcz", "Ashorn", "Rogaty strażnik spalonego lasu. Włada ogniem i ciemnością.", [e.DARK, e.FIRE], 2480.0, 6.9, 2.2,
		[&"szpon_cienia", &"kolec_nocy", &"slup_zaru", &"zacmienie"],
		{"title": "Rogi", "about": "Szybkie cięcie", "kind": k.SLASH, "damage": 76.0, "cooldown": 0.55, "windup": 0.08, "reach": 3.0, "spread": 100.0})
