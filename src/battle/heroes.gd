class_name Heroes
extends RefCounted
## The heroes of the prototype and their sets of skills.


class Hero:
	extends RefCounted
	var id: StringName
	var title: String
	var about: String
	var elements: Array[Elements.Kind]
	var health: float
	var speed: float
	## Distance the AI likes to keep.
	var likes: float
	## 0 = basic attack, 1-3 = skills, 4 = ultimate.
	var skills: Array[Skill] = []

	func color() -> Color:
		return Elements.COLORS[elements[0]]


const IDS: Array[StringName] = [&"iskrak", &"glazomir", &"szkwalia"]

static var _made: Dictionary[StringName, Hero] = {}


static func get_hero(id: StringName) -> Hero:
	if _made.is_empty():
		_iskrak()
		_glazomir()
		_szkwalia()
	return _made[id]


static func _add(id: StringName, title: String, about: String, element: Elements.Kind, health: float, speed: float, likes: float, skills: Array[Dictionary]) -> void:
	var hero := Hero.new()
	hero.id = id
	hero.title = title
	hero.about = about
	hero.elements = [element]
	hero.health = health
	hero.speed = speed
	hero.likes = likes
	for i: int in skills.size():
		var skill := Skill.make(skills[i])
		skill.element = element
		skill.ultimate = i == 4
		hero.skills.append(skill)
	_made[id] = hero


static func _iskrak() -> void:
	_add(&"iskrak", "Iskrak", "Strzelec. Pali z daleka, ale nie lubi tłoku.", Elements.Kind.FIRE, 2200.0, 6.2, 6.5, [
		{"title": "Iskra", "about": "Szybki pocisk", "kind": Skill.Kind.SHOT, "damage": 46.0, "cooldown": 0.5, "windup": 0.08, "reach": 9.0, "speed": 17.0},
		{"title": "Ogniste pióra", "about": "Trzy pociski w wachlarzu, odpychają", "kind": Skill.Kind.SHOT, "damage": 62.0, "cooldown": 5.0, "windup": 0.15, "reach": 8.0, "speed": 15.0, "count": 3, "spread": 30.0, "radius": 0.4, "knock": 9.0},
		{"title": "Słup żaru", "about": "Wybuch w wybranym miejscu, podpala i spowalnia", "kind": Skill.Kind.BLAST, "damage": 115.0, "cooldown": 7.0, "windup": 0.15, "reach": 8.0, "radius": 2.1, "delay": 0.6, "burn": 16.0, "knock": 4.0, "slow": 1.5},
		{"title": "Skok płomienia", "about": "Przelatujesz przez wroga", "kind": Skill.Kind.RUSH, "damage": 85.0, "cooldown": 8.0, "windup": 0.05, "reach": 5.5, "radius": 1.0, "speed": 26.0, "burn": 10.0},
		{"title": "Upadek Słońca", "about": "Ogromna kula ognia spada na arenę", "kind": Skill.Kind.BLAST, "damage": 560.0, "cooldown": 1.0, "windup": 0.3, "reach": 9.0, "radius": 4.8, "delay": 1.25, "burn": 20.0, "knock": 14.0},
	])


static func _glazomir() -> void:
	_add(&"glazomir", "Głazomir", "Mur z charakterem. Wolny, twardy, z bliska straszny.", Elements.Kind.EARTH, 2580.0, 5.9, 1.8, [
		{"title": "Kamienna pięść", "about": "Szeroki zamach", "kind": Skill.Kind.SLASH, "damage": 76.0, "cooldown": 0.65, "windup": 0.12, "reach": 2.9, "spread": 120.0, "knock": 2.0},
		{"title": "Toczący się głaz", "about": "Ogłusza trafionego", "kind": Skill.Kind.SHOT, "damage": 95.0, "cooldown": 6.0, "windup": 0.2, "reach": 10.0, "speed": 13.0, "radius": 0.85, "stun": 0.6, "knock": 7.0},
		{"title": "Skorupa", "about": "Tarcza na 4 sekundy, pod nią biegniesz szybciej", "kind": Skill.Kind.SHIELD, "damage": 300.0, "cooldown": 10.0, "windup": 0.05, "lasts": 4.0, "haste": 1.2},
		{"title": "Wstrząs", "about": "Uderzenie dookoła, spowalnia", "kind": Skill.Kind.NOVA, "damage": 110.0, "cooldown": 7.0, "windup": 0.28, "radius": 3.6, "slow": 1.6, "knock": 5.0},
		{"title": "Gniew Góry", "about": "Z ziemi wyrasta grzbiet skał", "kind": Skill.Kind.LINE, "damage": 540.0, "cooldown": 1.0, "windup": 0.35, "reach": 13.0, "radius": 2.2, "count": 7, "delay": 0.45, "stun": 0.8, "knock": 9.0},
	])


static func _szkwalia() -> void:
	_add(&"szkwalia", "Szkwalia", "Wichrowa bestia. Wpada, tnie i już jej nie ma.", Elements.Kind.AIR, 2400.0, 7.1, 4.5, [
		{"title": "Sierp wiatru", "about": "Bardzo szybki, krótki pocisk", "kind": Skill.Kind.SHOT, "damage": 38.0, "cooldown": 0.4, "windup": 0.05, "reach": 6.5, "speed": 20.0, "radius": 0.45},
		{"title": "Podmuch", "about": "Odrzuca wszystko przed Tobą", "kind": Skill.Kind.SLASH, "damage": 75.0, "cooldown": 6.0, "windup": 0.12, "reach": 5.0, "spread": 75.0, "knock": 15.0},
		{"title": "Szarża wichru", "about": "Długi skok z cięciem", "kind": Skill.Kind.RUSH, "damage": 85.0, "cooldown": 5.0, "windup": 0.04, "reach": 6.5, "radius": 1.0, "speed": 30.0},
		{"title": "Wir", "about": "Wciąga i spowalnia", "kind": Skill.Kind.BLAST, "damage": 90.0, "cooldown": 8.0, "windup": 0.1, "reach": 7.0, "radius": 2.6, "delay": 0.45, "knock": -9.0, "slow": 1.4},
		{"title": "Oko Cyklonu", "about": "Stajesz się burzą, która wciąga wroga", "kind": Skill.Kind.STORM, "damage": 58.0, "cooldown": 1.0, "windup": 0.3, "radius": 4.4, "lasts": 3.2, "knock": -3.0},
	])
