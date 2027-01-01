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
	var title: String
	var about: String
	var elements: Array[Elements.Kind] = []
	## Skills and ultimates.
	var skill: Skill
	## Weapons: what they do to the basic attack.
	var weapon: Dictionary = {}

	func color() -> Color:
		return Elements.COLORS[elements[0]]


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
	return card.elements[0] == Elements.Kind.NONE or card.elements[0] in get_card(hero).elements


## What the card does, in words and numbers for the player.
static func details(card: Card, level := 1) -> String:
	if card.type == Type.HERO:
		var hero := Heroes.get_hero(card.id)
		return "%s\nZdrowie %d   •   Szybkość %.1f   •   Atak: %s (%d)" % [card.about, roundi(hero.health * (1.0 + Heroes.LEVEL_HEALTH * (level - 1))), hero.speed,
			hero.skills[0].title, roundi(hero.skills[0].damage * (1.0 + Heroes.LEVEL_POWER * (level - 1)))]
	if card.type == Type.WEAPON:
		return card.about
	var s := card.skill
	var facts: Array[String] = []
	if s.kind == Skill.Kind.SHIELD:
		facts.append("Tarcza %d" % roundi(s.damage))
	elif s.damage > 0.0:
		var times := s.count if s.kind in [Skill.Kind.SHOT, Skill.Kind.RAIN] and s.count > 1 else 1
		if s.kind == Skill.Kind.STORM:
			times = roundi(s.lasts / BattleSim.TICK)
		facts.append("Obrażenia %d%s" % [roundi(s.damage), " × %d" % times if times > 1 else ""])
	if s.heal > 0.0:
		facts.append("Leczy %d" % roundi(s.heal))
	if s.drain > 0.0:
		facts.append("Oddaje Ci %d%% obrażeń" % roundi(s.drain * 100.0))
	if s.stun > 0.0:
		facts.append("Ogłusza %.1f s" % s.stun)
	if s.slow > 0.0:
		facts.append("Spowalnia %.1f s" % s.slow)
	if s.burn > 0.0:
		facts.append("Podpala")
	if not s.ultimate:
		facts.append("Odnowienie %d s" % roundi(s.cooldown))
	return "%s\n%s" % [card.about, "   •   ".join(facts)]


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


static func _fill() -> void:
	for id: StringName in Heroes.IDS:
		var hero := Heroes.get_hero(id)
		var rarity := Rarity.EPIC if hero.elements.size() > 1 else Rarity.RARE
		_add(id, Type.HERO, rarity, hero.elements, hero.title, hero.about)
	_skills()


static func _skills() -> void:
	var e := Elements.Kind
	var k := Skill.Kind
	var r := Rarity
	# fire
	_skill(&"ogniste_piora", e.FIRE, r.COMMON, "Ogniste pióra", "Trzy pociski w wachlarzu, odpychają.", {"kind": k.SHOT, "damage": 62.0, "cooldown": 5.0, "windup": 0.15, "reach": 8.0, "speed": 15.0, "count": 3, "spread": 30.0, "radius": 0.4, "knock": 9.0})
	_skill(&"slup_zaru", e.FIRE, r.COMMON, "Słup żaru", "Wybuch w wybranym miejscu.", {"kind": k.BLAST, "damage": 115.0, "cooldown": 7.0, "windup": 0.15, "reach": 8.0, "radius": 2.1, "delay": 0.6, "burn": 16.0, "knock": 4.0, "slow": 1.5})
	_skill(&"skok_plomienia", e.FIRE, r.RARE, "Skok płomienia", "Przelatujesz przez wroga.", {"kind": k.RUSH, "damage": 85.0, "cooldown": 8.0, "windup": 0.05, "reach": 5.5, "radius": 1.0, "speed": 26.0, "burn": 10.0})
	_skill(&"krag_ognia", e.FIRE, r.RARE, "Krąg ognia", "Pali wszystko dookoła Ciebie.", {"kind": k.NOVA, "damage": 115.0, "cooldown": 6.0, "windup": 0.15, "radius": 3.5, "burn": 24.0, "knock": 9.0})
	_ultimate(&"upadek_slonca", e.FIRE, r.EPIC, "Upadek Słońca", "Ogromna kula ognia spada na arenę.", {"kind": k.BLAST, "damage": 560.0, "windup": 0.3, "reach": 9.0, "radius": 4.8, "delay": 1.25, "burn": 20.0, "knock": 14.0})
	# earth
	_skill(&"toczacy_glaz", e.EARTH, r.COMMON, "Toczący się głaz", "Wielki kamień, który ogłusza.", {"kind": k.SHOT, "damage": 95.0, "cooldown": 6.0, "windup": 0.2, "reach": 10.0, "speed": 13.0, "radius": 0.85, "stun": 0.6, "knock": 7.0})
	_skill(&"skorupa", e.EARTH, r.COMMON, "Skorupa", "Tarcza na 4 sekundy, pod nią biegniesz szybciej.", {"kind": k.SHIELD, "damage": 300.0, "cooldown": 10.0, "windup": 0.05, "lasts": 4.0, "haste": 1.2})
	_skill(&"wstrzas", e.EARTH, r.COMMON, "Wstrząs", "Uderzenie dookoła.", {"kind": k.NOVA, "damage": 110.0, "cooldown": 7.0, "windup": 0.28, "radius": 3.6, "slow": 1.6, "knock": 5.0})
	_skill(&"skalny_szpic", e.EARTH, r.RARE, "Skalny szpic", "Krótki rząd kolców wyrasta przed Tobą i ogłusza.", {"kind": k.LINE, "damage": 155.0, "cooldown": 6.0, "windup": 0.12, "reach": 7.5, "radius": 1.5, "count": 4, "delay": 0.14, "stun": 0.7})
	_ultimate(&"gniew_gory", e.EARTH, r.EPIC, "Gniew Góry", "Z ziemi wyrasta grzbiet skał.", {"kind": k.LINE, "damage": 540.0, "windup": 0.35, "reach": 13.0, "radius": 2.2, "count": 7, "delay": 0.45, "stun": 0.8, "knock": 9.0})
	# air
	_skill(&"podmuch", e.AIR, r.COMMON, "Podmuch", "Odrzuca wszystko przed Tobą.", {"kind": k.SLASH, "damage": 75.0, "cooldown": 6.0, "windup": 0.12, "reach": 5.0, "spread": 75.0, "knock": 15.0})
	_skill(&"szarza_wichru", e.AIR, r.COMMON, "Szarża wichru", "Długi skok z cięciem.", {"kind": k.RUSH, "damage": 85.0, "cooldown": 5.0, "windup": 0.04, "reach": 6.5, "radius": 1.0, "speed": 30.0})
	_skill(&"wir", e.AIR, r.RARE, "Wir", "Wciąga wroga do środka.", {"kind": k.BLAST, "damage": 90.0, "cooldown": 8.0, "windup": 0.1, "reach": 7.0, "radius": 2.6, "delay": 0.45, "knock": -9.0, "slow": 1.4})
	_skill(&"stado_ostrzy", e.AIR, r.RARE, "Stado ostrzy", "Pięć cienkich ostrzy naraz.", {"kind": k.SHOT, "damage": 42.0, "cooldown": 6.0, "windup": 0.1, "reach": 7.0, "speed": 19.0, "count": 5, "spread": 48.0, "radius": 0.4})
	_ultimate(&"oko_cyklonu", e.AIR, r.EPIC, "Oko Cyklonu", "Stajesz się burzą, która wciąga wroga.", {"kind": k.STORM, "damage": 58.0, "windup": 0.3, "radius": 4.4, "lasts": 3.2, "knock": -3.0})
	# water
	_skill(&"harpun_fali", e.WATER, r.COMMON, "Harpun fali", "Przyciąga trafionego do Ciebie.", {"kind": k.SHOT, "damage": 80.0, "cooldown": 6.0, "windup": 0.14, "reach": 9.0, "speed": 19.0, "radius": 0.5, "knock": -15.0, "slow": 0.8})
	_skill(&"gejzer", e.WATER, r.COMMON, "Gejzer", "Woda wybija spod nóg wroga.", {"kind": k.BLAST, "damage": 105.0, "cooldown": 7.0, "windup": 0.12, "reach": 8.0, "radius": 1.9, "delay": 0.6, "stun": 0.6})
	_skill(&"perlowa_luska", e.WATER, r.RARE, "Perłowa łuska", "Tarcza, która przy okazji leczy.", {"kind": k.SHIELD, "damage": 170.0, "cooldown": 11.0, "windup": 0.05, "lasts": 4.0, "heal": 110.0})
	_skill(&"przyplyw", e.WATER, r.RARE, "Przypływ", "Szeroka, powolna fala.", {"kind": k.SHOT, "damage": 100.0, "cooldown": 7.0, "windup": 0.2, "reach": 9.0, "speed": 11.0, "radius": 1.3, "knock": 10.0})
	_ultimate(&"wielka_fala", e.WATER, r.EPIC, "Wielka Fala", "Ściana wody przetacza się przez arenę i kruszy skały.", {"kind": k.SHOT, "damage": 520.0, "windup": 0.4, "reach": 24.0, "speed": 13.0, "radius": 2.7, "knock": 16.0, "slow": 2.0})
	# light
	_skill(&"promien_switu", e.LIGHT, r.COMMON, "Promień świtu", "Cienki promień, prawie od razu.", {"kind": k.LINE, "damage": 95.0, "cooldown": 6.0, "windup": 0.22, "reach": 10.0, "radius": 0.8, "count": 8, "delay": 0.12})
	_skill(&"odlamki_blasku", e.LIGHT, r.COMMON, "Odłamki blasku", "Cztery świetlne odłamki.", {"kind": k.SHOT, "damage": 48.0, "cooldown": 5.0, "windup": 0.12, "reach": 8.0, "speed": 18.0, "count": 4, "spread": 34.0, "radius": 0.38})
	_skill(&"cieply_blask", e.LIGHT, r.RARE, "Ciepły blask", "Leczy Ciebie i razi wrogów obok.", {"kind": k.NOVA, "damage": 70.0, "cooldown": 10.0, "windup": 0.2, "radius": 3.2, "heal": 150.0})
	_skill(&"mgnienie", e.LIGHT, r.RARE, "Mgnienie", "Przeskakujesz jak błysk.", {"kind": k.RUSH, "damage": 95.0, "cooldown": 5.0, "windup": 0.03, "reach": 6.5, "radius": 0.9, "speed": 38.0})
	_ultimate(&"tysiac_switow", e.LIGHT, r.EPIC, "Tysiąc Świtów", "Deszcz gwiazd spada na wybrane miejsce.", {"kind": k.RAIN, "damage": 150.0, "windup": 0.35, "reach": 9.0, "radius": 1.9, "count": 11, "delay": 0.6, "spread": 4.2, "slow": 0.5})
	# darkness
	_skill(&"szpon_cienia", e.DARK, r.COMMON, "Szpon cienia", "Rozdziera i oddaje Ci życie.", {"kind": k.SLASH, "damage": 95.0, "cooldown": 6.0, "windup": 0.12, "reach": 3.8, "spread": 110.0, "drain": 0.5})
	_skill(&"kolec_nocy", e.DARK, r.COMMON, "Kolec nocy", "Szybki pocisk, który spowalnia.", {"kind": k.SHOT, "damage": 90.0, "cooldown": 5.0, "windup": 0.12, "reach": 9.0, "speed": 20.0, "radius": 0.45, "slow": 1.5})
	_skill(&"studnia_mroku", e.DARK, r.RARE, "Studnia mroku", "Wciąga i wysysa.", {"kind": k.BLAST, "damage": 160.0, "cooldown": 6.0, "windup": 0.08, "reach": 8.0, "radius": 3.0, "delay": 0.32, "knock": -8.0, "drain": 0.5, "slow": 1.4})
	_skill(&"krok_w_cien", e.DARK, r.RARE, "Krok w cień", "Znikasz i wychodzisz za wrogiem.", {"kind": k.RUSH, "damage": 80.0, "cooldown": 7.0, "windup": 0.04, "reach": 6.0, "radius": 1.0, "speed": 32.0, "drain": 0.3})
	_ultimate(&"zacmienie", e.DARK, r.EPIC, "Zaćmienie", "Czarne słońce wciąga wszystko i oddaje Ci siły.", {"kind": k.BLAST, "damage": 500.0, "windup": 0.35, "reach": 8.0, "radius": 4.9, "delay": 1.3, "knock": -12.0, "drain": 0.35})
	# for everybody
	_skill(&"echo", e.NONE, r.COMMON, "Echo", "Prosty pocisk. Pasuje każdemu.", {"kind": k.SHOT, "damage": 85.0, "cooldown": 5.0, "windup": 0.12, "reach": 9.0, "speed": 17.0, "radius": 0.5})
	_skill(&"zryw", e.NONE, r.COMMON, "Zryw", "Dodatkowy szybki doskok.", {"kind": k.RUSH, "damage": 80.0, "cooldown": 5.0, "windup": 0.03, "reach": 5.5, "radius": 0.9, "speed": 28.0})
	_skill(&"lyk_z_targu", e.NONE, r.RARE, "Łyk z targu", "Nie pytaj, co w nim jest. Leczy.", {"kind": k.SHIELD, "damage": 60.0, "cooldown": 12.0, "windup": 0.25, "lasts": 2.0, "heal": 190.0})
	_ultimate(&"glos_kolosa", e.NONE, r.LEGENDARY, "Głos Kolosa", "Olbrzym ryczy razem z Tobą. Cała okolica drży.", {"kind": k.NOVA, "damage": 540.0, "windup": 0.35, "radius": 6.2, "delay": 0.9, "knock": 18.0, "stun": 1.0})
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
