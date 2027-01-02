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
	var rarity := Cards.Rarity.RARE
	var passive := Passives.Kind.NONE
	var health: float
	var speed: float
	## Distance the AI likes to keep.
	var likes: float
	var basic: Skill
	## Passives.KETTLE: the basic attack of the giant.
	var giant: Skill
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

const IDS: Array[StringName] = [&"iskrak", &"glazomir", &"szkwalia", &"perlosz", &"switka", &"zgliszcz", &"velmo", &"fulmi", &"kettlo", &"rootusk", &"umbrelle", &"basalda", &"rimvald", &"glimra", &"tarkana", &"sirrok", &"ossandra", &"benthra", &"aurelin", &"morvane", &"mirello", &"carmesine", &"tidara"]
## Live in the valley and can be scanned; the others only pass through (src/land/strangers.gd).
const WILD: Array[StringName] = [&"iskrak", &"glazomir", &"szkwalia", &"perlosz", &"switka", &"zgliszcz", &"rootusk"]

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
	for value: String in ["id", "title_key", "about_key", "elements", "rarity", "passive", "health", "speed", "likes", "basic", "own"]:
		hero.set(value, from.get(value))
	hero.skills = [Cards.arm(from.basic, Cards.get_card(weapon))]
	if from.giant:
		hero.giant = Cards.arm(from.giant, Cards.get_card(weapon))
	for card: StringName in cards:
		hero.skills.append(Cards.get_card(card).skill)
	hero.level = level
	if level > 1:
		hero.health *= 1.0 + LEVEL_HEALTH * (level - 1)
		for i: int in hero.skills.size():
			hero.skills[i] = _stronger(hero.skills[i], level)
		if hero.giant:
			hero.giant = _stronger(hero.giant, level)
	return hero


static func _stronger(skill: Skill, level: int) -> Skill:
	var out := skill.copy()
	for what: StringName in Skill.POWER:
		out.set(what, out.get(what) * (1.0 + LEVEL_POWER * (level - 1)))
	return out


static func _add(id: StringName, title: String, about: String, elements: Array[Elements.Kind], rarity: Cards.Rarity, passive: Passives.Kind,
		health: float, speed: float, likes: float, own: Array[StringName], basic: Dictionary) -> Hero:
	var hero := Hero.new()
	hero.id = id
	hero.title_key = title
	hero.about_key = about
	hero.elements = elements
	hero.rarity = rarity
	hero.passive = passive
	hero.health = health
	hero.speed = speed
	hero.likes = likes
	hero.own = own
	hero.basic = Skill.make(basic)
	hero.basic.element = elements[0]
	_made[id] = hero
	return hero


static func _make_all() -> void:
	var e := Elements.Kind
	var k := Skill.Kind
	var p := Passives.Kind
	var r := Cards.Rarity
	_add(&"iskrak", "Ignik", "Strzelec. Pali z daleka, ale nie lubi tłoku.", [e.FIRE], r.COMMON, p.OIL, 2320.0, 4.8, 6.5,
		[&"ogniste_piora", &"slup_zaru", &"skok_plomienia", &"upadek_slonca"],
		{"title": "Iskra", "about": "Szybki pocisk", "kind": k.SHOT, "damage": 48.0, "cooldown": 0.5, "windup": 0.08, "reach": 9.0, "speed": 17.0})
	_add(&"glazomir", "Boldrum", "Mur z charakterem. Wolny, twardy, z bliska straszny.", [e.EARTH], r.COMMON, p.ROCK, 3090.0, 4.8, 1.8,
		[&"toczacy_glaz", &"skorupa", &"wstrzas", &"gniew_gory"],
		{"title": "Kamienna pięść", "about": "Szeroki zamach", "kind": k.SLASH, "damage": 63.0, "cooldown": 0.7, "windup": 0.12, "reach": 2.9, "spread": 120.0, "knock": 2.0})
	_add(&"szkwalia", "Squalia", "Wichrowa bestia. Wpada, tnie i już jej nie ma.", [e.AIR], r.RARE, p.WIND, 2540.0, 5.5, 4.5,
		[&"podmuch", &"szarza_wichru", &"wir", &"oko_cyklonu"],
		{"title": "Sierp wiatru", "about": "Bardzo szybki, krótki pocisk", "kind": k.SHOT, "damage": 38.0, "cooldown": 0.4, "windup": 0.05, "reach": 6.5, "speed": 20.0, "radius": 0.45})
	_add(&"perlosz", "Perlok", "Pancerny krab o miękkim sercu. Przyciąga, topi i sam się łata.", [e.WATER], r.RARE, p.SPILL, 2640.0, 4.7, 5.5,
		[&"harpun_fali", &"gejzer", &"perlowa_luska", &"wielka_fala"],
		{"title": "Bąbel", "about": "Duży, niezbyt szybki pocisk", "kind": k.SHOT, "damage": 50.0, "cooldown": 0.62, "windup": 0.1, "reach": 7.0, "speed": 16.0, "radius": 0.6})
	_add(&"switka", "Lumoth", "Ćma, która zjadła latarnię. Krucha, ale razi z bardzo daleka.", [e.LIGHT], r.RARE, p.FAR, 2060.0, 5.1, 7.0,
		[&"promien_switu", &"odlamki_blasku", &"cieply_blask", &"tysiac_switow"],
		{"title": "Pyłek światła", "about": "Bardzo daleki pocisk", "kind": k.SHOT, "damage": 40.0, "cooldown": 0.46, "windup": 0.07, "reach": 10.5, "speed": 19.0, "radius": 0.35})
	_add(&"zgliszcz", "Ashorn", "Rogaty strażnik spalonego lasu. Włada ogniem i ciemnością.", [e.DARK, e.FIRE], r.EPIC, p.RISE, 2230.0, 5.4, 2.2,
		[&"szpon_cienia", &"kolec_nocy", &"slup_zaru", &"zacmienie"],
		{"title": "Rogi", "about": "Szybkie cięcie", "kind": k.SLASH, "damage": 76.0, "cooldown": 0.55, "windup": 0.08, "reach": 3.0, "spread": 100.0})
	_add(&"velmo", "Velmo", "Handlarz sekretów w porcelanowej masce. Kradnie czas i oddaje go z procentem.", [e.DARK], r.RARE, p.POCKET, 2370.0, 5.5, 4.4,
		[&"to_chyba_twoje", &"szpon_cienia", &"kolec_nocy", &"zacmienie"],
		{"title": "Drobne", "about": "Szybka moneta", "kind": k.SHOT, "damage": 50.0, "cooldown": 0.45, "windup": 0.06, "reach": 6.5, "speed": 19.0, "radius": 0.35})
	_add(&"fulmi", "Fulmi", "Goniec burzy. Dostarcza pioruny pod same drzwi, zwykle na czas.", [e.FIRE, e.AIR], r.EPIC, p.PARCELS, 2140.0, 5.5, 5.0,
		[&"ekspres", &"szarza_wichru", &"slup_zaru", &"burza_za_pobraniem"],
		{"title": "Zwarcie", "about": "Szybka iskra", "kind": k.SHOT, "damage": 42.0, "cooldown": 0.46, "windup": 0.06, "reach": 7.5, "speed": 20.0, "radius": 0.35})
	_add(&"kettlo", "Kettlo", "Stary czajnik, który połknął echo olbrzyma. Radzimy nie stać przy gwizdku.", [e.FIRE, e.WATER], r.LEGENDARY, p.KETTLE, 2500.0, 4.6, 5.0,
		[&"gwizdek", &"gejzer", &"slup_zaru", &"wrzatek"],
		{"title": "Syk", "about": "Kłąb gorącej pary", "kind": k.SHOT, "damage": 44.0, "cooldown": 0.56, "windup": 0.08, "reach": 7.0, "speed": 15.0, "radius": 0.5}).giant = Skill.make(
		{"title": "Pięści z pary", "about": "Zamach olbrzyma", "element": e.FIRE, "kind": k.SLASH, "damage": 100.0, "cooldown": 0.55, "windup": 0.1, "reach": 3.8, "spread": 130.0, "knock": 3.0})
	_add(&"rootusk", "Rootusk", "Dzik z błota i korzeni. Nie zatrzymuje się. Żaba na grzbiecie nie ma z tym problemu.", [e.EARTH, e.WATER], r.COMMON, p.RUNNING, 2760.0, 5.4, 1.9,
		[&"zaorane", &"gejzer", &"wstrzas", &"gniew_gory"],
		{"title": "Szable", "about": "Zamach kłami", "kind": k.SLASH, "damage": 66.0, "cooldown": 0.68, "windup": 0.1, "reach": 3.1, "spread": 110.0, "knock": 2.0})
	_add(&"umbrelle", "Umbrelle", "Dla Lumeni za ciemna, dla Umbrin za jasna. Parasol nosi na obie pogody.", [e.LIGHT, e.DARK], r.EPIC, p.SHADE, 2420.0, 5.1, 5.0,
		[&"zamiana", &"promien_switu", &"kolec_nocy", &"ani_dzien_ani_noc"],
		{"title": "Szpic parasola", "about": "Szybki promyk", "kind": k.SHOT, "damage": 48.0, "cooldown": 0.47, "windup": 0.06, "reach": 7.5, "speed": 19.0, "radius": 0.35})
	_add(&"basalda", "Basalda", "Karmi kolosy lawą z kotła starszego niż targ. Kto odmówi dokładki, ten jej nie przeżyje.", [e.FIRE, e.EARTH], r.RARE, p.CRUST, 2900.0, 4.5, 4.8,
		[&"dokladka", &"slup_zaru", &"wstrzas", &"upadek_slonca"],
		{"title": "Chlust", "about": "Ciężka porcja lawy", "kind": k.SHOT, "damage": 64.0, "cooldown": 0.68, "windup": 0.11, "reach": 6.5, "speed": 15.0, "radius": 0.5})
	_add(&"rimvald", "Rimvald", "Kapitan statku, który zamarzł sto lat temu. On jeden wyszedł z lodu, ale nie cały.", [e.WATER, e.AIR], r.EPIC, p.FROZEN, 2140.0, 5.0, 2.6,
		[&"cienki_lod", &"harpun_fali", &"podmuch", &"zero_absolutne"],
		{"title": "Glewia", "about": "Długie, zimne cięcie", "kind": k.SLASH, "damage": 64.0, "cooldown": 0.64, "windup": 0.1, "reach": 3.5, "spread": 100.0})
	_add(&"glimra", "Glimra", "Kradnie najpiękniejsze kryształy, żeby zobaczyć, jak błyszczą, gdy pękają.", [e.LIGHT, e.EARTH], r.EPIC, p.SPLIT, 2270.0, 5.2, 6.0,
		[&"blyskotka", &"promien_switu", &"wstrzas", &"arcydzielo"],
		{"title": "Odprysk", "about": "Szybki odłamek, który lubi kryształy", "kind": k.SHOT, "damage": 48.0, "cooldown": 0.47, "windup": 0.06, "reach": 8.5, "speed": 19.0, "radius": 0.35})
	_add(&"tarkana", "Tarkana", "Mistrzyni areny ze słońcem w pięściach. Śmieje się najgłośniej wtedy, gdy oberwie.", [e.FIRE, e.LIGHT], r.RARE, p.CHEER, 2600.0, 5.1, 2.1,
		[&"pokaz_co_potrafisz", &"slup_zaru", &"odlamki_blasku", &"upadek_slonca"],
		{"title": "Złota pięść", "about": "Ciężki sierpowy", "kind": k.SLASH, "damage": 59.0, "cooldown": 0.62, "windup": 0.1, "reach": 2.9, "spread": 110.0, "knock": 2.0})
	_add(&"sirrok", "Sirrok", "Kobra z piaskowca, starsza od pustyni. Nigdzie się nie spieszy, bo i tak wszystko w końcu do niej spływa.", [e.EARTH, e.AIR], r.COMMON, p.CRUMBLE, 2700.0, 5.0, 2.7,
		[&"lotne_piaski", &"wir", &"wstrzas", &"gniew_gory"],
		{"title": "Ukąszenie", "about": "Długi, wąski cios kłami", "kind": k.SLASH, "damage": 66.0, "cooldown": 0.68, "windup": 0.1, "reach": 3.5, "spread": 70.0})
	_add(&"ossandra", "Ossandra", "Prowadzi bal, z którego nikt nie wraca sam. Ubiera się w to, co zostało po gościach.", [e.DARK, e.EARTH], r.RARE, p.LEFTOVERS, 2320.0, 5.1, 5.0,
		[&"ostatni_taniec", &"kolec_nocy", &"toczacy_glaz", &"zacmienie"],
		{"title": "Żebro", "about": "Ostra kość z wachlarza", "kind": k.SHOT, "damage": 43.0, "cooldown": 0.5, "windup": 0.07, "reach": 7.0, "speed": 18.0, "radius": 0.4})
	_add(&"benthra", "Benthra", "Diwa z najgłębszej części oceanu. Każdy pamięta jej koncert, bo dla większości był ostatni.", [e.WATER, e.DARK], r.COMMON, p.ARIA, 2690.0, 4.7, 4.8,
		[&"wysokie_c", &"harpun_fali", &"kolec_nocy", &"wielka_fala"],
		{"title": "Pojedynczy ton", "about": "Szeroki krąg dźwięku", "kind": k.SHOT, "damage": 56.0, "cooldown": 0.6, "windup": 0.09, "reach": 6.5, "speed": 16.0, "radius": 0.48})
	_add(&"aurelin", "Aurelin", "Maluje zorze na zamówienie. Twierdzi, że wojna to tylko źle dobrane kolory.", [e.AIR, e.LIGHT], r.EPIC, p.COLOURS, 2200.0, 5.2, 5.6,
		[&"pociagniecie_pedzla", &"promien_switu", &"podmuch", &"wernisaz"],
		{"title": "Kropla farby", "about": "Szybki chlapnięty kleks", "kind": k.SHOT, "damage": 46.0, "cooldown": 0.47, "windup": 0.06, "reach": 7.5, "speed": 19.0, "radius": 0.38})
	_add(&"morvane", "Morvane", "Przychodzi, gdy gasną światła. Niczego nie zabiera, tylko zostaje w pamięci.", [e.DARK, e.AIR], r.EPIC, p.FEAR, 2210.0, 5.4, 2.3,
		[&"szpony_snu", &"szpon_cienia", &"podmuch", &"najdluzsza_noc"],
		{"title": "Pazury", "about": "Szybkie cięcie szponami", "kind": k.SLASH, "damage": 66.0, "cooldown": 0.56, "windup": 0.08, "reach": 3.0, "spread": 105.0})
	_add(&"mirello", "Mirello", "Aktor z płynnego lustra. Zagra Twoją rolę lepiej niż Ty i jeszcze się za Ciebie ukłoni.", [e.WATER, e.LIGHT], r.LEGENDARY, p.ROLE, 2340.0, 5.2, 5.4,
		[&"dubler", &"promien_switu", &"gejzer", &"bis"],
		{"title": "Zajączek", "about": "Szybki odblask z lustra", "kind": k.SHOT, "damage": 43.0, "cooldown": 0.47, "windup": 0.06, "reach": 7.5, "speed": 19.0, "radius": 0.38})
	_add(&"carmesine", "Carmesine", "Nudzi się od trzystu lat. Zaprasza na kolację i nie mówi, kto jest w menu.", [e.DARK], r.EPIC, p.RUBIES, 2100.0, 5.1, 5.2,
		[&"rubinowe_nietoperze", &"kolec_nocy", &"krok_w_cien", &"czerwony_ksiezyc"],
		{"title": "Rubinowy kolec", "about": "Szybki, ostry klejnot", "kind": k.SHOT, "damage": 45.0, "cooldown": 0.52, "windup": 0.07, "reach": 6.6, "speed": 18.0, "radius": 0.36})
	_add(&"tidara", "Tidara", "Im większy sztorm, tym głośniej się śmieje. Brumbo też, tylko ma więcej zębów.", [e.WATER], r.RARE, p.SURF, 2600.0, 5.5, 2.6,
		[&"lap_mnie", &"harpun_fali", &"gejzer", &"wielka_fala"],
		{"title": "Plask!", "about": "Brumbo wali płetwą", "kind": k.SLASH, "damage": 67.0, "cooldown": 0.58, "windup": 0.1, "reach": 3.15, "spread": 125.0})
