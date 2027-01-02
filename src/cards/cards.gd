class_name Cards
extends RefCounted
## Every card of the game: heroes, skills, ultimates and weapons.

enum Type { HERO, SKILL, ULTIMATE, WEAPON }
enum Rarity { COMMON, RARE, EPIC, LEGENDARY }

const TYPE_NAMES: Array[String] = ["Bohater", "Umiejętność", "Supermoc", "Broń"]
const RARITY_NAMES: Array[String] = ["Zwykła", "Rzadka", "Epicka", "Legendarna"]


class Card:
	extends RefCounted
	var id: StringName
	var type: Type
	var rarity: Rarity
	var title: String:
		get: return Lang.t(title)
	var about: String:
		get: return Lang.t(about)
	var elements: Array[Elements.Kind] = []
	## A unique card: the only hero who may use it, and who brings it along.
	var owner: StringName
	## Skills and ultimates.
	var skill: Skill
	## Weapons: what they do to the basic attack.
	var weapon: Dictionary = {}

	func color() -> Color:
		return Elements.COLORS[elements[0]]


## What the second part of a skill is called.
const EXTRA_NAMES: Dictionary[Skill.Trick, String] = {Skill.Trick.STICK: "Wybuch", Skill.Trick.SHELL: "Odłamki", Skill.Trick.SHATTER: "Kawałek skały",
	Skill.Trick.RETURN: "Powrót", Skill.Trick.FINALE: "Finał", Skill.Trick.ANSWER: "Perła", Skill.Trick.CARRY: "O ścianę", Skill.Trick.SWARM: "Rozbłysk",
	Skill.Trick.LIFE_BALL: "Oddaje Ci", Skill.Trick.BATS: "Każdy oddaje Ci", Skill.Trick.CATCH: "W drodze powrotnej", Skill.Trick.RING: "Za przekroczenie", Skill.Trick.WATCH: "Za ukradzioną sekundę", Skill.Trick.EXPRESS: "Za paczkę", Skill.Trick.CROWN: "Iskra", Skill.Trick.PAL: "Skok głazu",
	Skill.Trick.PINCH: "Leczy Cię o", Skill.Trick.FOREST: "Żar co pół sekundy", Skill.Trick.FURROW: "Korzenie", Skill.Trick.SWAP: "Wybuch ciemności", Skill.Trick.LADLE: "Stopiona skała", Skill.Trick.MASTERPIECE: "Gdy pęka", Skill.Trick.NONE: "Drugi błysk",
	Skill.Trick.NOTE: "Krótka nuta", Skill.Trick.VERNISSAGE: "Finał", Skill.Trick.CLAWS: "Gdy wróg patrzy", Skill.Trick.DOUBLE: "Odłamki"}

static var _all: Dictionary[StringName, Card] = {}


static func all() -> Dictionary[StringName, Card]:
	if _all.is_empty():
		_fill()
	return _all


static func get_card(id: StringName) -> Card:
	return all().get(id)


## May this hero use this card?
static func fits(card: Card, hero: StringName) -> bool:
	if card.type == Type.HERO:
		return false
	if card.owner:
		return card.owner == hero
	return card.elements.all(func(element: Elements.Kind) -> bool: return element == Elements.Kind.NONE or element in get_card(hero).elements)


## Unique cards of a hero.
static func unique(hero: StringName) -> Array[StringName]:
	return all().keys().filter(func(id: StringName) -> bool: return get_card(id).owner == hero)


## What the card does, in words and numbers for the player.
static func details(card: Card, level := 1) -> String:
	if card.type == Type.HERO:
		var hero := Heroes.get_hero(card.id)
		return Lang.t("%s\n%s: %s\nZdrowie %d   •   Szybkość %.1f   •   Atak: %s (%d)") % [card.about, Passives.title(hero.passive).trim_suffix("!"), Passives.about(hero.passive), roundi(hero.health * (1.0 + Heroes.LEVEL_HEALTH * (level - 1))), hero.speed,
			hero.skills[0].title, roundi(hero.skills[0].damage * (1.0 + Heroes.LEVEL_POWER * (level - 1)))]
	if card.type == Type.WEAPON:
		return card.about
	var s := card.skill
	var facts: Array[String] = []
	if s.trick == Skill.Trick.DOUBLE:
		facts.append(Lang.t("Sobowtór stoi %s s, strzał %d") % [_seconds(s.lasts), roundi(s.damage)])
	elif s.trick == Skill.Trick.ENCORE:
		facts.append(Lang.t("Rola z siłą %d%% w każdym z trzech luster") % roundi(Passives.ROLE * BattleSim.ENCORE * 100.0))
		facts.append(Lang.t("Samo światło %d%s") % [roundi(s.damage), " × 3"])
	elif s.kind == Skill.Kind.SHIELD:
		facts.append(Lang.t("Tarcza %d") % roundi(s.damage))
	elif s.damage > 0.0:
		var times := s.count if s.kind in [Skill.Kind.SHOT, Skill.Kind.RAIN] and s.count > 1 else (2 if s.trick == Skill.Trick.REPEAT else 3 if s.trick in [Skill.Trick.HALVES, Skill.Trick.NIGHT, Skill.Trick.VERNISSAGE] else 1)
		if s.kind == Skill.Kind.STORM:
			times = roundi(s.lasts / BattleSim.TICK)
		facts.append(Lang.t("Obrażenia %s%d%s") % [Lang.t("co chwilę ") if s.trick == Skill.Trick.TWISTER else "", roundi(s.damage), " × %d" % times if times > 1 else ""])
	if s.extra > 0.0:
		facts.append("%s %d%s" % [Lang.t(EXTRA_NAMES.get(s.trick, "Potem")), roundi(s.extra), " × %d" % BattleSim.DOUBLE_SHARDS if s.trick == Skill.Trick.DOUBLE else ""])
	if s.trick == Skill.Trick.STROKE:
		facts.append(Lang.t("Zielona leczy %d/s, fioletowa boli %d/s, przez %s s") % [roundi(s.pool_heal), roundi(s.pool_damage), _seconds(s.pool)])
	elif s.pool_damage > 0.0:
		facts.append(Lang.t("%s pali %d/s przez %s s") % [Lang.t("Para") if s.trick in [Skill.Trick.CLOUD, Skill.Trick.FISTS] else Lang.t("Ogień") if s.pool_hole > 0.0 or not (s.ultimate or s.trick == Skill.Trick.LADLE) else Lang.t("Lawa"), roundi(s.pool_damage), _seconds(s.pool)])
	if s.pool_heal > 0.0 and s.trick != Skill.Trick.STROKE:
		facts.append(Lang.t("Krąg leczy %d/s przez %s s") % [roundi(s.pool_heal), _seconds(s.pool)])
	if s.element == Elements.Kind.WATER and s.pool > 0.0 and s.pool_damage <= 0.0:
		facts.append((Lang.t("Lód na ziemi %s s") if s.trick == Skill.Trick.THIN_ICE else Lang.t("Woda na ziemi %s s")) % _seconds(s.pool))
	if s.rocks_for > 0.0:
		facts.append((Lang.t("Poroża stoją %s s") if s.trick == Skill.Trick.ANTLERS else Lang.t("Skały stoją %s s")) % _seconds(s.rocks_for))
	if s.heal > 0.0:
		facts.append(Lang.t("Leczy %d") % roundi(s.heal))
	if s.drain > 0.0:
		facts.append(Lang.t("Oddaje Ci %d%% obrażeń") % roundi(s.drain * 100.0))
	if s.trick == Skill.Trick.MOON:
		facts.append(Lang.t("Księżyc świeci %s s") % _seconds(s.lasts))
	if s.stun > 0.0:
		facts.append(Lang.t("Ogłusza %s s") % _seconds(s.stun))
	if s.root > 0.0:
		facts.append(Lang.t("Trzyma w miejscu %s s") % _seconds(s.root))
	if s.slow > 0.0:
		facts.append(Lang.t("Spowalnia %s s") % _seconds(s.slow))
	if not s.ultimate:
		facts.append(Lang.t("Odnowienie %d s") % roundi(s.cooldown))
	return "%s\n%s" % [card.about, "   •   ".join(facts)]


static func _seconds(seconds: float) -> String:
	return Lang.number(seconds)


static func _add(id: StringName, type: Type, rarity: Rarity, elements: Array[Elements.Kind], title: String, about: String) -> Card:
	var card := Card.new()
	card.id = id
	card.type = type
	card.rarity = rarity
	card.elements = elements
	card.title = title
	card.about = about
	_all[id] = card
	return card


static func _skill(id: StringName, element: Elements.Kind, rarity: Rarity, title: String, about: String, values: Dictionary) -> void:
	var card := _add(id, Type.SKILL, rarity, [element], title, about)
	card.skill = Skill.make(values)
	card.skill.card = id
	card.skill.title = title
	card.skill.about = about
	card.skill.element = element


static func _ultimate(id: StringName, element: Elements.Kind, rarity: Rarity, title: String, about: String, values: Dictionary) -> void:
	_skill(id, element, rarity, title, about, values)
	_all[id].type = Type.ULTIMATE
	_all[id].skill.ultimate = true
	_all[id].skill.cooldown = 1.0


## Only for one hero; `also` = the second element of the card.
static func _only_for(hero: StringName, id: StringName, also := Elements.Kind.NONE) -> void:
	_all[id].owner = hero
	if also:
		_all[id].elements.append(also)
		_all[id].skill.also = also


static func _fill() -> void:
	for id: StringName in Heroes.IDS:
		var hero := Heroes.get_hero(id)
		_add(id, Type.HERO, hero.rarity, hero.elements, hero.title_key, hero.about_key)
	_skills()


static func _skills() -> void:
	var e := Elements.Kind
	var k := Skill.Kind
	var t := Skill.Trick
	var r := Rarity
	# fire: leaves burning ground
	_skill(&"ogniste_piora", e.FIRE, r.COMMON, "Ogniste pióra", "Trzy pióra wbijają się tam, gdzie celujesz, i po chwili wybuchają.", {"kind": k.SHOT, "trick": t.STICK, "damage": 32.0, "extra": 74.0, "cooldown": 5.0, "windup": 0.15, "reach": 8.0, "speed": 17.0, "count": 3, "spread": 26.0, "radius": 0.35, "delay": 0.65, "pool_radius": 1.45, "knock": 7.0})
	_skill(&"slup_zaru", e.FIRE, r.COMMON, "Słup żaru", "Wybuch, po którym ziemia dalej się pali.", {"kind": k.BLAST, "damage": 100.0, "cooldown": 7.0, "windup": 0.15, "reach": 8.0, "radius": 2.1, "delay": 0.5, "knock": 3.0, "pool": 3.5, "pool_radius": 2.0, "pool_damage": 40.0})
	_skill(&"skok_plomienia", e.FIRE, r.RARE, "Skok płomienia", "Przelatujesz przez wroga i zostawiasz za sobą ścieżkę ognia.", {"kind": k.RUSH, "damage": 75.0, "cooldown": 8.0, "windup": 0.05, "reach": 6.0, "radius": 1.0, "speed": 26.0, "pool": 3.0, "pool_radius": 0.95, "pool_damage": 36.0})
	_skill(&"krag_ognia", e.FIRE, r.RARE, "Krąg ognia", "Zamyka Was w płonącym pierścieniu. Każde przekroczenie parzy.", {"kind": k.NOVA, "trick": t.RING, "extra": 60.0, "damage": 85.0, "cooldown": 7.0, "windup": 0.15, "radius": 3.3, "pool": 4.5, "pool_radius": 4.3, "pool_hole": 3.1, "pool_damage": 60.0})
	_ultimate(&"upadek_slonca", e.FIRE, r.EPIC, "Upadek Słońca", "Ogromna kula ognia spada na arenę i zostawia jezioro lawy.", {"kind": k.BLAST, "damage": 520.0, "windup": 0.3, "reach": 9.0, "radius": 4.8, "delay": 0.85, "knock": 10.0, "pool": 5.0, "pool_radius": 4.6, "pool_damage": 75.0, "pool_slow": true})
	# earth: changes the arena
	_skill(&"toczacy_glaz", e.EARTH, r.COMMON, "Toczący się głaz", "Im dalej się toczy, tym jest większy i mocniejszy. Ogłusza.", {"kind": k.SHOT, "trick": t.GROW, "damage": 80.0, "cooldown": 6.0, "windup": 0.2, "reach": 11.0, "speed": 13.0, "radius": 0.75, "stun": 0.6, "knock": 7.0})
	_skill(&"skorupa", e.EARTH, r.COMMON, "Skorupa", "Tarcza na 4 sekundy. Gdy pęka, odłamki lecą na wszystkie strony.", {"kind": k.SHIELD, "trick": t.SHELL, "damage": 150.0, "extra": 90.0, "cooldown": 10.0, "windup": 0.05, "lasts": 4.0, "haste": 1.2, "radius": 2.9, "knock": 9.0})
	_skill(&"wstrzas", e.EARTH, r.COMMON, "Wstrząs", "Uderzenie dookoła. Dwie najbliższe skały pękają i lecą we wroga.", {"kind": k.NOVA, "trick": t.SHATTER, "damage": 105.0, "extra": 36.0, "cooldown": 7.0, "windup": 0.28, "radius": 3.6, "slow": 1.6, "knock": 5.0})
	_skill(&"skalny_szpic", e.EARTH, r.RARE, "Skalny szpic", "Ogłusza i stawia za plecami wroga ścianę skał. Nie ma dokąd uciec.", {"kind": k.LINE, "damage": 125.0, "cooldown": 7.0, "windup": 0.12, "reach": 7.5, "radius": 1.2, "count": 5, "delay": 0.25, "stun": 0.7, "across": true, "rocks_for": 4.5, "rock_radius": 0.75})
	_ultimate(&"gniew_gory", e.EARTH, r.EPIC, "Gniew Góry", "Z ziemi wyrasta grzbiet skał i przez chwilę dzieli arenę na pół.", {"kind": k.LINE, "damage": 580.0, "windup": 0.35, "reach": 13.0, "radius": 2.5, "count": 7, "delay": 0.3, "stun": 0.8, "knock": 9.0, "rocks_for": 6.0, "rock_radius": 1.05})
	# air: returns and shifts
	_skill(&"podmuch", e.AIR, r.COMMON, "Podmuch", "Odrzuca wroga i zawraca jego pociski (ale nie supermoce).", {"kind": k.SLASH, "trick": t.DEFLECT, "damage": 75.0, "cooldown": 6.0, "windup": 0.1, "reach": 5.0, "spread": 80.0, "knock": 15.0})
	_skill(&"szarza_wichru", e.AIR, r.COMMON, "Szarża wichru", "Skok z cięciem. Gdy trafisz, od razu możesz skoczyć drugi raz.", {"kind": k.RUSH, "trick": t.AGAIN, "damage": 49.0, "cooldown": 6.0, "windup": 0.04, "reach": 6.5, "radius": 1.0, "speed": 30.0})
	_skill(&"wir", e.AIR, r.RARE, "Wir", "Powolna trąba powietrzna sunie naprzód i wciąga wroga.", {"kind": k.SHOT, "trick": t.TWISTER, "damage": 37.0, "cooldown": 8.0, "windup": 0.1, "reach": 11.0, "speed": 5.5, "radius": 1.9, "pull": 4.2})
	_skill(&"stado_ostrzy", e.AIR, r.RARE, "Stado ostrzy", "Pięć ostrzy leci przed siebie i wraca do Ciebie jak bumerang.", {"kind": k.SHOT, "trick": t.RETURN, "damage": 36.0, "extra": 32.0, "cooldown": 7.0, "windup": 0.1, "reach": 7.0, "speed": 18.0, "count": 5, "spread": 48.0, "radius": 0.4})
	_ultimate(&"oko_cyklonu", e.AIR, r.EPIC, "Oko Cyklonu", "Stajesz się burzą, która wciąga wroga, a na koniec ciska nim daleko.", {"kind": k.STORM, "trick": t.FINALE, "damage": 50.0, "extra": 150.0, "windup": 0.3, "radius": 4.4, "lasts": 3.0, "pull": 3.4})
	# water: wets and carries away
	_skill(&"harpun_fali", e.WATER, r.COMMON, "Harpun fali", "Przyciąga trafionego do Ciebie, a gdy trafi w skałę: Ciebie do niej.", {"kind": k.SHOT, "trick": t.HOOK, "damage": 72.0, "cooldown": 6.0, "windup": 0.14, "reach": 9.5, "speed": 20.0, "radius": 0.5, "slow": 0.8})
	_skill(&"gejzer", e.WATER, r.COMMON, "Gejzer", "Najpierw kałuża, w której grzęzną nogi, potem wybuch. W kałuży woda boli mocniej.", {"kind": k.BLAST, "damage": 115.0, "cooldown": 7.0, "windup": 0.12, "reach": 8.0, "radius": 1.9, "delay": 0.5, "stun": 0.5, "pool": 5.0, "pool_radius": 2.5, "pool_slow": true})
	_skill(&"perlowa_luska", e.WATER, r.RARE, "Perłowa łuska", "Leczy i osłania. Kto uderzy w łuskę, dostaje perłą.", {"kind": k.SHIELD, "trick": t.ANSWER, "damage": 95.0, "extra": 26.0, "cooldown": 11.0, "windup": 0.05, "lasts": 4.0, "heal": 90.0})
	_skill(&"przyplyw", e.WATER, r.RARE, "Przypływ", "Fala porywa wroga ze sobą. Jeśli dowiezie go do ściany, ogłusza.", {"kind": k.SHOT, "trick": t.CARRY, "damage": 90.0, "extra": 50.0, "cooldown": 7.0, "windup": 0.2, "reach": 11.0, "speed": 13.0, "radius": 1.3})
	_ultimate(&"wielka_fala", e.WATER, r.EPIC, "Wielka Fala", "Ściana wody kruszy skały, a za nią cała droga stoi pod wodą.", {"kind": k.SHOT, "damage": 370.0, "windup": 0.4, "reach": 24.0, "speed": 13.0, "radius": 2.7, "knock": 16.0, "pool": 5.0, "pool_radius": 2.6, "pool_slow": true})
	# light: bounces and marks
	_skill(&"promien_switu", e.LIGHT, r.COMMON, "Promień świtu", "Trafia od razu i odbija się od skał i ścian. Po odbiciu boli mocniej.", {"kind": k.BEAM, "damage": 88.0, "cooldown": 6.0, "windup": 0.22, "reach": 20.0, "radius": 0.3, "count": 2})
	_skill(&"odlamki_blasku", e.LIGHT, r.COMMON, "Odłamki blasku", "Krążą wokół Ciebie i same ruszają na wroga. Trzy trafienia to rozbłysk.", {"kind": k.SHOT, "trick": t.SWARM, "damage": 34.0, "extra": 60.0, "cooldown": 7.0, "windup": 0.12, "reach": 9.0, "speed": 14.0, "count": 4, "radius": 0.34})
	_skill(&"cieply_blask", e.LIGHT, r.RARE, "Ciepły blask", "Zostawia krąg światła, który leczy Cię, dopóki w nim stoisz.", {"kind": k.NOVA, "damage": 70.0, "cooldown": 10.0, "windup": 0.2, "radius": 3.0, "heal": 60.0, "pool": 4.5, "pool_radius": 2.8, "pool_heal": 30.0})
	_skill(&"mgnienie", e.LIGHT, r.RARE, "Mgnienie", "Znikasz i pojawiasz się gdzie indziej. Błyska w obu miejscach. Dotknięcie ucieka, przeciągnięcie celuje.", {"kind": k.BLINK, "damage": 80.0, "extra": 60.0, "cooldown": 6.0, "windup": 0.03, "reach": 6.5, "radius": 1.9, "delay": 0.1})
	_ultimate(&"tysiac_switow", e.LIGHT, r.EPIC, "Tysiąc Świtów", "Gwiazdy spadają jedna po drugiej i gonią wroga.", {"kind": k.RAIN, "trick": t.CHASE, "damage": 95.0, "windup": 0.35, "reach": 9.0, "radius": 1.8, "count": 11, "delay": 0.6, "spread": 3.4})
	# darkness: steals and deceives
	_skill(&"szpon_cienia", e.DARK, r.COMMON, "Szpon cienia", "Kradnie szybkość: wróg zwalnia, a Ty przyspieszasz.", {"kind": k.SLASH, "trick": t.THIEF, "damage": 105.0, "cooldown": 6.0, "windup": 0.12, "reach": 3.8, "spread": 110.0, "slow": 2.0})
	_skill(&"kolec_nocy", e.DARK, r.COMMON, "Kolec nocy", "Wyrywa wrogowi życie, które wraca do Ciebie.", {"kind": k.SHOT, "trick": t.LIFE_BALL, "damage": 88.0, "extra": 55.0, "cooldown": 6.0, "windup": 0.12, "reach": 9.0, "speed": 19.0, "radius": 0.45})
	_skill(&"studnia_mroku", e.DARK, r.RARE, "Studnia mroku", "Pułapka. Czeka w ziemi, aż ktoś w nią wejdzie, i wtedy go wciąga. Połóż ją tam, dokąd idzie wróg.", {"kind": k.BLAST, "trick": t.TRAP, "damage": 150.0, "cooldown": 6.0, "windup": 0.08, "reach": 8.0, "radius": 2.7, "delay": 0.32, "knock": -8.0, "slow": 1.4, "lasts": 9.0})
	_skill(&"krok_w_cien", e.DARK, r.RARE, "Krok w cień", "Znikasz i wychodzisz wrogowi za plecami.", {"kind": k.BLINK, "trick": t.BEHIND, "damage": 105.0, "cooldown": 7.0, "windup": 0.06, "reach": 6.5, "radius": 1.7, "delay": 0.16})
	_ultimate(&"zacmienie", e.DARK, r.EPIC, "Zaćmienie", "Czarne słońce ściąga wszystko do siebie, zanim uderzy. Oddaje Ci siły.", {"kind": k.BLAST, "trick": t.SUCTION, "damage": 480.0, "windup": 0.35, "reach": 8.0, "radius": 4.7, "delay": 1.2, "pull": 4.4, "drain": 0.35})
	# for everybody
	_skill(&"echo", e.NONE, r.COMMON, "Echo", "Pocisk, który po chwili leci drugi raz. Pasuje każdemu.", {"kind": k.SHOT, "trick": t.REPEAT, "damage": 52.0, "cooldown": 5.0, "windup": 0.12, "reach": 9.0, "speed": 17.0, "radius": 0.5})
	_skill(&"zryw", e.NONE, r.COMMON, "Zryw", "Taranujesz wroga i pchasz go przed sobą. O ścianę boli bardziej.", {"kind": k.RUSH, "trick": t.CARRY, "damage": 65.0, "extra": 55.0, "cooldown": 6.0, "windup": 0.05, "reach": 6.0, "radius": 0.9, "speed": 24.0})
	_skill(&"lyk_z_targu", e.NONE, r.RARE, "Łyk z targu", "Leczy, a do tego losowo: szybkie nogi, twarda skóra albo drugi oddech.", {"kind": k.SHIELD, "trick": t.LUCKY, "damage": 50.0, "cooldown": 12.0, "windup": 0.25, "lasts": 2.0, "heal": 95.0})
	_ultimate(&"glos_kolosa", e.NONE, r.LEGENDARY, "Głos Kolosa", "Olbrzym ryczy razem z Tobą. Trzy kręgi, każdy dalej. Schronisz się tylko tam, gdzie już huknęło.", {"kind": k.NOVA, "trick": t.WAVES, "damage": 540.0, "windup": 0.35, "radius": 7.5, "delay": 0.75, "knock": 18.0, "stun": 1.0})
	# unique: each belongs to one hero and fits their passive
	_skill(&"goraca_glowa", e.FIRE, r.COMMON, "Gorąca głowa", "Zostawiasz swoje ognisko. Parzy każdego, kto podejdzie, i samo strzela iskrami.", {"kind": k.BLAST, "trick": t.CROWN, "damage": 45.0, "extra": 16.0, "cooldown": 9.0, "windup": 0.12, "reach": 6.5, "radius": 1.8, "delay": 0.35, "lasts": 5.0, "pool": 5.0, "pool_radius": 1.7, "pool_damage": 28.0})
	_only_for(&"iskrak", &"goraca_glowa")
	_skill(&"kamienny_kumpel", e.EARTH, r.COMMON, "Kamienny kumpel", "Mały głaz chodzi za Tobą i skacze na wroga. Dopóki jest z Tobą, zawsze stoisz przy skale.", {"kind": k.NOVA, "trick": t.PAL, "damage": 60.0, "extra": 44.0, "cooldown": 11.0, "windup": 0.15, "radius": 2.4, "lasts": 7.0, "knock": 4.0})
	_only_for(&"glazomir", &"kamienny_kumpel")
	_skill(&"wietrzna_sfora", e.AIR, r.RARE, "Wietrzna sfora", "Dwie bestie z wiatru gonią wroga i przeskakują skały. Biegniesz wtedy szybciej.", {"kind": k.SHOT, "trick": t.WOLVES, "damage": 48.0, "cooldown": 7.0, "windup": 0.1, "reach": 13.0, "speed": 11.0, "count": 2, "spread": 70.0, "radius": 0.6, "knock": 3.0})
	_only_for(&"szkwalia", &"wietrzna_sfora")
	_skill(&"wielkie_szczypce", e.WATER, r.RARE, "Wielkie szczypce", "Wodne szczypce łapią wroga i nie puszczają. To, co wycisną, leczy Ciebie.", {"kind": k.BLAST, "trick": t.PINCH, "damage": 105.0, "extra": 75.0, "cooldown": 7.0, "windup": 0.12, "reach": 7.5, "radius": 1.9, "delay": 0.45, "stun": 0.85})
	_only_for(&"perlosz", &"wielkie_szczypce")
	_skill(&"do_swiatla", e.LIGHT, r.RARE, "Do światła!", "Latarnia ze skrzydłami wabi wroga, a na koniec oślepia. Nareszcie ktoś inny leci do lampy.", {"kind": k.BLAST, "trick": t.LURE, "damage": 150.0, "cooldown": 8.0, "windup": 0.12, "reach": 8.5, "radius": 2.5, "delay": 2.0, "pull": 3.4, "slow": 1.2, "knock": 5.0})
	_only_for(&"switka", &"do_swiatla")
	_skill(&"to_chyba_twoje", e.DARK, r.RARE, "To chyba Twoje?", "Rzucasz wrogowi pod nogi zegarek, który zaraz wybuchnie. Im więcej sekund mu ukradniesz, tym mocniej.", {"kind": k.BLAST, "trick": t.WATCH, "damage": 84.0, "extra": 20.0, "cooldown": 6.0, "windup": 0.1, "reach": 7.5, "radius": 2.2, "delay": 0.6, "knock": 5.0})
	_only_for(&"velmo", &"to_chyba_twoje")
	_skill(&"ekspres", e.AIR, r.EPIC, "Ekspres", "Piorun skacze przez Twoje paczki prosto do wroga, nawet zza skały. Każda paczka go wzmacnia.", {"kind": k.BEAM, "trick": t.EXPRESS, "damage": 80.0, "extra": 14.0, "cooldown": 7.0, "windup": 0.22, "reach": 8.0, "radius": 0.35, "count": 0})
	_only_for(&"fulmi", &"ekspres", e.FIRE)
	_ultimate(&"burza_za_pobraniem", e.FIRE, r.EPIC, "Burza za pobraniem", "Pioruny gonią wroga jeden po drugim. Każda leżąca paczka dokłada jeszcze jeden.", {"kind": k.RAIN, "trick": t.BILL, "damage": 118.0, "windup": 0.3, "reach": 9.0, "radius": 1.9, "count": 7, "delay": 0.5, "spread": 2.6, "gap": 0.26})
	_only_for(&"fulmi", &"burza_za_pobraniem", e.AIR)
	_skill(&"gwizdek", e.FIRE, r.EPIC, "Gwizdek", "Chmura pary parzy wroga i ukrywa Cię, dopóki w niej stoisz i nie atakujesz.", {"kind": k.NOVA, "trick": t.CLOUD, "damage": 72.0, "cooldown": 8.0, "windup": 0.12, "radius": 3.0, "knock": 6.0, "pool": 4.5, "pool_radius": 3.1, "pool_damage": 34.0})
	_only_for(&"kettlo", &"gwizdek", e.WATER)
	_ultimate(&"wrzatek", e.WATER, r.LEGENDARY, "Wrzątek", "Arenę zalewa para, a z niej spadają pięści olbrzyma. Każda zostawia wrzącą kałużę.", {"kind": k.RAIN, "trick": t.FISTS, "damage": 165.0, "windup": 0.35, "reach": 9.0, "radius": 2.6, "count": 5, "delay": 0.65, "spread": 3.0, "gap": 0.42, "stun": 0.25, "pool": 3.0, "pool_radius": 2.5, "pool_damage": 36.0, "pool_slow": true})
	_only_for(&"kettlo", &"wrzatek", e.FIRE)
	_skill(&"poroze_z_popiolu", e.DARK, r.EPIC, "Poroże z popiołu", "Płonące poroża wyrastają z ziemi jedno za drugim i zostają jako ściana. Im mniej masz życia, tym dalej sięgają.", {"kind": k.LINE, "trick": t.ANTLERS, "damage": 126.0, "cooldown": 6.0, "windup": 0.15, "reach": 6.5, "radius": 1.15, "count": 5, "delay": 0.25, "stun": 0.5, "knock": 4.0, "rocks_for": 2.2, "rock_radius": 0.55})
	_only_for(&"zgliszcz", &"poroze_z_popiolu", e.FIRE)
	_ultimate(&"las_pamieta", e.DARK, r.EPIC, "Las pamięta", "Spalony las zamyka wroga w kręgu, pali i się zaciska. Wyrwie się tylko unikiem, ale drzewa go poparzą. Gdy już raz wstaniesz z popiołu, las jest większy.", {"kind": k.BLAST, "trick": t.FOREST, "damage": 470.0, "extra": 52.0, "windup": 0.35, "reach": 8.0, "radius": 4.3, "delay": 2.6, "slow": 1.0, "drain": 0.25})
	_only_for(&"zgliszcz", &"las_pamieta", e.FIRE)
	_skill(&"zaorane", e.EARTH, r.COMMON, "Zaorane", "Szarża ryje w ziemi bruzdę, a z niej po chwili wyrastają korzenie. Kogo złapią, ten nie ucieknie. Chyba że unikiem.", {"kind": k.RUSH, "trick": t.FURROW, "damage": 70.0, "extra": 55.0, "cooldown": 7.0, "windup": 0.12, "reach": 7.0, "radius": 1.0, "speed": 20.0, "delay": 0.55, "root": 1.1, "pool": 2.6, "pool_radius": 1.15, "pool_slow": true})
	_only_for(&"rootusk", &"zaorane", e.WATER)
	_skill(&"zamiana", e.LIGHT, r.EPIC, "Zamiana", "Zamieniasz się miejscami ze swoim cieniem. Przy Tobie błyska światło, a tam, skąd znikasz, wybucha ciemność.", {"kind": k.BLINK, "trick": t.SWAP, "damage": 85.0, "extra": 105.0, "cooldown": 6.0, "windup": 0.05, "reach": 30.0, "radius": 2.2, "delay": 0.2, "slow": 1.0})
	_only_for(&"umbrelle", &"zamiana", e.DARK)
	_ultimate(&"ani_dzien_ani_noc", e.LIGHT, r.EPIC, "Ani dzień, ani noc", "Wielki krąg dzieli się na pół. Uderza dzień, potem noc i jeszcze raz dzień. Bezpieczna jest zawsze tylko druga połowa.", {"kind": k.BLAST, "trick": t.HALVES, "damage": 300.0, "windup": 0.35, "reach": 8.5, "radius": 5.0, "delay": 0.8, "gap": 0.75, "slow": 0.8})
	_only_for(&"umbrelle", &"ani_dzien_ani_noc", e.DARK)
	_skill(&"dokladka", e.FIRE, r.RARE, "Dokładka", "Chochla lawy ląduje przed Tobą i zostaje na ziemi. Skała, której dotknie, topi się i też wybucha lawą.", {"kind": k.BLAST, "trick": t.LADLE, "damage": 105.0, "extra": 80.0, "cooldown": 6.0, "windup": 0.16, "reach": 6.5, "radius": 1.9, "delay": 0.4, "knock": 3.0, "pool": 3.2, "pool_radius": 1.8, "pool_damage": 38.0})
	_only_for(&"basalda", &"dokladka", e.EARTH)
	_skill(&"cienki_lod", e.WATER, r.EPIC, "Cienki lód", "Glewia uderza w ziemię i puszcza drogę z lodu. Wróg na niej nie zahamuje ani nie skręci, a Ty jedziesz szybciej.", {"kind": k.LINE, "trick": t.THIN_ICE, "damage": 105.0, "cooldown": 7.0, "windup": 0.14, "reach": 8.0, "radius": 1.2, "count": 6, "delay": 0.15, "knock": 6.0, "pool": 2.8, "pool_radius": 1.3})
	_only_for(&"rimvald", &"cienki_lod", e.AIR)
	_ultimate(&"zero_absolutne", e.WATER, r.EPIC, "Zero absolutne", "Mróz zatrzymuje pociski w powietrzu, a wróg zwalnia z każdą chwilą. Jedno cięcie rozbija wszystko, a pociski lecą z powrotem.", {"kind": k.NOVA, "trick": t.ZERO, "damage": 430.0, "windup": 0.3, "radius": 6.0, "delay": 1.9, "slow": 1.0, "knock": 8.0})
	_only_for(&"rimvald", &"zero_absolutne", e.AIR)
	_skill(&"blyskotka", e.LIGHT, r.EPIC, "Błyskotka", "Wielki kryształ spada tam, gdzie celujesz, i zostaje. Strzał, który przez niego przejdzie, dzieli się aż na pięć.", {"kind": k.BLAST, "trick": t.GEM, "damage": 115.0, "cooldown": 6.0, "windup": 0.1, "reach": 8.0, "radius": 2.1, "delay": 0.32, "knock": 3.0})
	_only_for(&"glimra", &"blyskotka", e.EARTH)
	_ultimate(&"arcydzielo", e.LIGHT, r.EPIC, "Arcydzieło", "Z nieba spada olbrzymi kryształ. Światło biegnie z niego do wroga i przez każdy Twój kryształ, tnie arenę, a na koniec wszystko pęka naraz.", {"kind": k.BLAST, "trick": t.MASTERPIECE, "damage": 170.0, "extra": 260.0, "windup": 0.35, "reach": 8.5, "radius": 2.9, "delay": 0.75, "knock": 4.0})
	_only_for(&"glimra", &"arcydzielo", e.EARTH)
	_skill(&"pokaz_co_potrafisz", e.FIRE, r.RARE, "Pokaż, co potrafisz!", "Rozkładasz ręce i czekasz na cios. Zaboli słabiej i nie przerwie serii, a Ty oddasz pięścią ze słońca: im mocniej oberwiesz, tym mocniej. Jeśli nikt nie uderzy, pięść jest słaba.", {"kind": k.SHIELD, "trick": t.DARE, "damage": 84.0, "extra": 170.0, "cooldown": 6.5, "windup": 0.05, "lasts": 1.2, "reach": 7.5, "radius": 0.9, "speed": 20.0, "knock": 9.0})
	_only_for(&"tarkana", &"pokaz_co_potrafisz", e.LIGHT)
	_skill(&"lotne_piaski", e.EARTH, r.COMMON, "Lotne piaski", "Nurkujesz w ziemię i wynurzasz się tam, gdzie celujesz. Zostaje lej, który wciąga. Uwaga: ślad na piasku zdradza drogę.", {"kind": k.BLINK, "trick": t.QUICKSAND, "damage": 105.0, "cooldown": 7.0, "windup": 0.08, "reach": 7.5, "radius": 2.1, "pull": 3.3, "pool": 2.8, "pool_radius": 2.9, "pool_damage": 20.0})
	_only_for(&"sirrok", &"lotne_piaski", e.AIR)
	_skill(&"ostatni_taniec", e.DARK, r.RARE, "Ostatni taniec", "Łańcuch kręgów wiąże Cię z wrogiem. Żadne nie odejdzie dalej, niż on pozwala, a na koniec się zaciska. Wróg zerwie go tylko unikiem.", {"kind": k.SHOT, "trick": t.DANCE, "damage": 80.0, "extra": 75.0, "cooldown": 7.0, "windup": 0.12, "reach": 7.5, "speed": 18.0, "radius": 0.5, "lasts": 2.8})
	_only_for(&"ossandra", &"ostatni_taniec", e.EARTH)
	_skill(&"wysokie_c", e.WATER, r.COMMON, "Wysokie C", "Trzymaj przycisk, a Benthra trzyma nutę. Im dłużej, tym szerszy i mocniejszy krąg, a cała nuta ogłusza. Mocny cios wroga przerywa śpiew.", {"kind": k.NOVA, "trick": t.NOTE, "damage": 185.0, "extra": 70.0, "cooldown": 7.0, "windup": 0.08, "radius": 5.6, "lasts": 1.4, "knock": 7.0})
	_only_for(&"benthra", &"wysokie_c", e.DARK)
	_skill(&"pociagniecie_pedzla", e.LIGHT, r.EPIC, "Pociągnięcie pędzla", "Malujesz na ziemi smugę w barwie, na którą przyszła kolej. Zielona leczy Cię, gdy po niej chodzisz, niebieska spowalnia wroga, fioletowa go parzy.", {"kind": k.LINE, "trick": t.STROKE, "damage": 92.0, "cooldown": 6.0, "windup": 0.12, "reach": 8.0, "radius": 1.2, "count": 6, "delay": 0.15, "pool": 4.0, "pool_radius": 1.35, "pool_damage": 46.0, "pool_heal": 38.0, "pool_slow": true})
	_only_for(&"aurelin", &"pociagniecie_pedzla", e.AIR)
	_ultimate(&"wernisaz", e.LIGHT, r.EPIC, "Wernisaż", "Zorza spada na arenę w trzech pasach: zielony leczy Ciebie, niebieski spowalnia, fioletowy boli najmocniej. Na koniec wybuchają wszystkie naraz.", {"kind": k.BLAST, "trick": t.VERNISSAGE, "damage": 170.0, "extra": 300.0, "windup": 0.35, "reach": 8.5, "radius": 1.45, "delay": 0.7, "knock": 4.0})
	_only_for(&"aurelin", &"wernisaz", e.AIR)
	_skill(&"szpony_snu", e.DARK, r.EPIC, "Szpony snu", "Rozpływasz się w dym i wychodzisz wrogowi za plecami. Jeśli zdąży się odwrócić i spojrzeć na Ciebie, szpony są słabsze.", {"kind": k.BLINK, "trick": t.CLAWS, "damage": 138.0, "extra": 66.0, "cooldown": 7.0, "windup": 0.05, "reach": 7.0, "radius": 2.1, "delay": 0.18})
	_only_for(&"morvane", &"szpony_snu", e.AIR)
	_ultimate(&"najdluzsza_noc", e.DARK, r.EPIC, "Najdłuższa noc", "Gaśnie światło i wróg widzi tylko to, co tuż obok. Chodzisz niewidzialny i trzy razy skaczesz na niego z mroku. Przed każdym skokiem błysną Twoje oczy.", {"kind": k.NOVA, "trick": t.NIGHT, "damage": 165.0, "count": 3, "windup": 0.35, "radius": 1.45, "slow": 0.7})
	_only_for(&"morvane", &"najdluzsza_noc", e.AIR)
	_skill(&"dubler", e.WATER, r.EPIC, "Dubler", "Zostawiasz w lustrze swojego sobowtóra i wymykasz się na bok. Strzela jak Ty, tylko słabiej. Kto go rozbije, oberwie odłamkami.", {"kind": k.NOVA, "trick": t.DOUBLE, "damage": 22.0, "extra": 26.0, "cooldown": 10.0, "windup": 0.08, "radius": 1.2, "lasts": 6.0})
	_only_for(&"mirello", &"dubler", e.LIGHT)
	_ultimate(&"bis", e.LIGHT, r.LEGENDARY, "Bis!", "Trzy lustra stają wokół wroga i naraz grają ostatnią rolę, którą mu skradłeś. Jeśli jeszcze żadnej nie masz, tylko błyskają, słabiej.", {"kind": k.BLAST, "trick": t.ENCORE, "damage": 72.0, "windup": 0.3, "reach": 9.0, "radius": 3.0, "delay": 0.7})
	_only_for(&"mirello", &"bis", e.WATER)
	_skill(&"rubinowe_nietoperze", e.DARK, r.EPIC, "Rubinowe nietoperze", "Stado leci dwoma łukami i zamyka się tam, gdzie wskażesz. Każdy nietoperz, który ugryzie, wraca do Ciebie ze zdrowiem.", {"kind": k.SHOT, "trick": t.BATS, "damage": 24.0, "extra": 9.0, "cooldown": 7.0, "windup": 0.12, "reach": 8.5, "speed": 15.0, "radius": 0.4, "count": 6, "spread": 130.0})
	_only_for(&"carmesine", &"rubinowe_nietoperze")
	_ultimate(&"czerwony_ksiezyc", e.DARK, r.EPIC, "Czerwony księżyc", "Wschodzi krwawy księżyc. Póki świeci, każdy Twój cios wybija z wroga kroplę życia, a wszystkie krople same lecą do Ciebie.", {"kind": k.NOVA, "trick": t.MOON, "damage": 210.0, "windup": 0.35, "radius": 4.6, "delay": 0.5, "slow": 1.2, "lasts": 7.0})
	_only_for(&"carmesine", &"czerwony_ksiezyc")
	_skill(&"lap_mnie", e.WATER, r.RARE, "Łap mnie!", "Wyskakujesz w górę i nikt Cię nie dosięgnie, a Brumbo taranuje wroga sam. Potem zawraca, trafia jeszcze raz i łapie Cię na grzbiet.", {"kind": k.SHOT, "trick": t.CATCH, "damage": 98.0, "extra": 56.0, "cooldown": 7.0, "windup": 0.1, "reach": 7.5, "speed": 17.0, "radius": 0.95, "knock": 7.0})
	_only_for(&"tidara", &"lap_mnie")
	# weapons
	_add(&"widly_mgiel", Type.WEAPON, r.RARE, [e.NONE], "Widły mgieł", "Strzelcy wypuszczają dwa słabsze pociski naraz. Walczący z bliska sięgają dalej.").weapon = {"twin": true}
	_add(&"mlot_dzwonnika", Type.WEAPON, r.RARE, [e.NONE], "Młot dzwonnika", "Atak podstawowy jest wolniejszy, ale mocny i odpycha.").weapon = {"damage": 1.48, "cooldown": 1.5, "knock": 5.0}
	_add(&"igly_swierszcza", Type.WEAPON, r.RARE, [e.NONE], "Igły świerszcza", "Atak podstawowy jest dużo szybszy, ale słabszy.").weapon = {"damage": 0.71, "cooldown": 0.62}


## The basic attack of a hero with a weapon in hand.
static func arm(basic: Skill, weapon: Card) -> Skill:
	var out := basic.copy()
	if weapon == null:
		return out
	var w := weapon.weapon
	if w.get("twin", false):
		if out.kind == Skill.Kind.SHOT:
			out.count = 2
			out.spread = 9.0
			out.damage *= 0.62
		else:
			out.reach *= 1.25
			out.damage *= 0.95
	out.damage *= w.get("damage", 1.0)
	out.cooldown *= w.get("cooldown", 1.0)
	out.knock += w.get("knock", 0.0)
	return out
