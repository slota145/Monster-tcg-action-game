class_name LandSim
extends RefCounted
## The rules of an expedition, without any picture: a keeper with a lantern, creatures that each need another
## approach, and wisps (echoes of skills). Fixed steps, like BattleSim. Light on a creature fills its scan.

const STEP := 1.0 / 60.0
const HALF := Vector2(33.0, 21.0)
const BODY := 0.5
const SPEED := 6.0
const QUIET_SPEED := 2.7
## The lantern: how far, how wide (radians to each side), how fast it turns.
const REACH := 8.5
const WIDE := 0.34
const TURN := 3.4
## Its magic: seconds of light when full. It comes back by itself, the faster the longer the lantern rests:
## nothing for REST seconds, then WAKE seconds of light per second, growing by GROWTH every second.
const ENERGY := 12.0
const REST := 0.5
const WAKE := 0.6
const GROWTH := 0.92
## A lantern used up to the end lights again from this part of full.
const RELIGHT := 0.25
## Seconds until an old lamp burns again.
const LAMP_REST := 40.0
const BAITS := 3
const BAIT_THROW := 5.0
const START := Vector2(0.0, 2.5)
const LADDER := Vector2(0.0, 0.0)
const POND := Vector3(19.0, 11.0, 6.0)

## What Mirello does: waits for somebody to watch, bows, changes places, waits for the answer, takes it.
enum Act { WAIT, BOW, CHANGE, GUESS, END }
enum Mood { CALM, FLEE, EAT, HIDE, AWAKE, SCANNED, GONE }

const PLACES: Dictionary[StringName, Vector2] = {
	&"iskrak": Vector2(-20, -12), &"szkwalia": Vector2(1, -14), &"glazomir": Vector2(22, -11),
	&"perlosz": Vector2(19, 11), &"switka": Vector2(-3, 14), &"zgliszcz": Vector2(-25, 9),
	&"rootusk": Vector2(8, 13.5),
}
## Seconds of light a scan takes.
const NEEDS: Dictionary[StringName, float] = {
	&"iskrak": 5.0, &"szkwalia": 5.6, &"glazomir": 6.5, &"perlosz": 5.5, &"switka": 5.0, &"zgliszcz": 3.0,
	&"velmo": 5.5, &"fulmi": 3.5, &"kettlo": 4.0, &"rootusk": 5.0, &"umbrelle": 4.5,
	&"basalda": 6.0, &"rimvald": 5.0, &"glimra": 3.5,
	&"sirrok": 4.8, &"tarkana": 3.0, &"ossandra": 3.0,
	&"benthra": 3.0, &"aurelin": 3.3, &"morvane": 4.6, &"mirello": 3.0, &"carmesine": 9.0, &"tidara": 14.0,
}
const HINTS: Dictionary[StringName, String] = {
	&"iskrak": "Lubi się bawić w berka: goni tego, kto ucieka. Odejdź od niego, a potem stań i zaświeć.",
	&"szkwalia": "Ma świetny słuch. Rzuć przynętę i podejdź po cichu, gdy je.",
	&"glazomir": "Śpi. Podejdź po cichu; obudzony zamienia się w głaz i tupie.",
	&"perlosz": "Długie światło go płoszy. Świeć krótko, z daleka, i czekaj, aż wyjrzy.",
	&"switka": "Leci do zapalonej latarni. Nie ruszaj się i prowadź za nią światło.",
	&"zgliszcz": "Strażnik. Pozwoli się zeskanować tylko temu, kto go pokona.",
	&"velmo": "Skrada się do Ciebie, gdy latarnia nie świeci. Daj mu podejść i zaświeć mu prosto w maskę!",
	&"fulmi": "Pogubił trzy paczki. Po pierwszej zegar rusza: zbierz wszystkie, zanim wystygną, a sam przybiegnie.",
	&"rootusk": "Światło go złości i zaraz szarżuje! Odskocz tak, żeby wpadł na drzewo albo skałę, i świeć, gdy kręci mu się w głowie.",
	&"umbrelle": "Jej cień chodzi, gdzie chce. Stań tak, żeby świecić naraz na nią i na niego.",
	&"basalda": "Ogień jej przygasa. Podgrzej kocioł światłem i utrzymaj żar na zielonym polu. Za dużo i lawa wykipi!",
	&"rimvald": "Lód trzyma tylko chwilę, a światło go topi. Wejdź za nim na staw, idź cicho, świeć krótko i zmieniaj krę.",
	&"glimra": "Zwykłe światło ją nudzi. Podejdź do kryształu, a obróci się do następnego celu. Poprowadź promień przez wszystkie trzy aż do niej.",
	&"sirrok": "Gdy znudzi mu się jedno miejsce, sunie pod piaskiem w inne. Biegnij za śladem i świeć, kiedy się wygrzewa.",
	&"tarkana": "Chce się sprawdzić! Zgaś latarnię, podejdź i błyśnij jej w oczy tuż przed ciosem. Trzy razy z rzędu.",
	&"ossandra": "Zaprasza do tańca. Stawaj na fioletowych kręgach, zanim zgasną. Siedem kroków i karta jest Twoja.",
	&"benthra": "Śpiewa nutę i czeka na odpowiedź. Trzymaj światło tak długo, jak trwała nuta, aż krąg się wypełni. Cztery razy.",
	&"aurelin": "Maluje trzema kolorami. Przejdź przez zasłonę w kolorze, o który prosi, i oświetl go zabarwioną latarnią.",
	&"morvane": "Skrada się w ciemności i boi się światła. Szukaj jego oczu, odwróć się do niego i świeć, zanim podejdzie.",
	&"mirello": "Gra w trzy lustra: najpierw się ukłoni, potem zamieni miejscami z odbiciami. Nie spuszczaj go z oka i zaświeć na prawdziwego. Trzy razy.",
	&"carmesine": "Zaprasza na kolację, ale tylko po ciemku. Zgaś latarnię, przejdź między nietoperzami i zostań przy niej. Światło ją przegoni.",
	&"tidara": "Ściga się z każdym! Gdy ruszy, wskocz na falę za Brumbo i trzymaj się jej, a poniesie Cię tak szybko jak ich.",
	&"kettlo": "Legenda doliny. Ma dużo zdrowia, więc walczy z nim cała drużyna, bohater po bohaterze.",
}
const WISP_NEEDS := 2.6
## Velmo: how close he has to be to be caught red-handed, and for how long he then stands.
const RED_HANDED := 5.0
const CAUGHT := 2.5
## Fulmi: parcels to find, and the time for the rest of them after the first one.
## Rootusk: seconds of light until he is angry, how fast and far he charges, how long his head spins after a crash.
const TEMPER := 1.3
const WARNING := 0.75
const CHARGE := 11.5
const CHARGE_FAR := 15.0
const DIZZY := 4.6
## Umbrelle: how far from her the shadow walks, and how long it stands the light before it goes elsewhere.
const SHADE_FAR := 3.0
const SHADE_PATIENCE := 2.6
## Basalda: how fast light heats the cauldron and how fast it cools; lava is thick, so it needs INERTIA seconds to
## change its mind. Between GOOD.x and GOOD.y it cooks as it should; at 1 it boils over.
const HEATS := 0.34
const COOLS := 0.13
const INERTIA := 0.45
const GOOD := Vector2(0.48, 0.80)
const SPLASH := 5.0
## Rimvald: his ice. How much a floe under the keeper loses each second from weight, light and running, how fast a
## free one grows back, how long a broken one is open water, and from how near his armour can be seen through.
const WEIGHT := 0.05
const MELTING := 0.36
const STAMPING := 0.5
const FREEZING := 0.14
const OPEN_WATER := 6.0
## So weak it cracks aloud: time to go.
const CRACKS := 0.45
const FLOE := 1.45
const ICE_NEAR := 4.3
## Glimra: how far from her the crystals stand, how near the keeper turns one, how fast it turns, how well it has to
## point, and through how many the light must go before she likes it.
const PRISMS := 3
const PRISMS_FAR := 3.5
const TOUCH := 1.9
const PRISM_TURN := 1.9
const POINTS := 0.05
## Sirrok: how long he lies in one place, how fast and far he goes under the sand.
const BASKS := 3.4
const BURROWS := 5.3
const BURROWS_FAR := 9.5
## Tarkana: blows to answer in a row, how long before a blow the light has to come on, and how near she wants to be.
const SPARS := 3
const BLINK := 0.8
const SPAR_NEAR := 3.2
## Ossandra: steps to make, seconds for each, how far from her they are and how near is on it.
const STEPS := 7
const BEAT := 2.0
const DANCE_FAR := 3.1
const ON_STEP := 1.25
## Benthra: notes to answer, how long they are, how exact the light has to be, and how long she waits for it.
const NOTES := 4
const NOTE_LONG := Vector2(0.6, 1.7)
const IN_TUNE := 0.35
const LISTENS := 4.0
## Aurelin: how far from him the three veils hang, and how near one the lantern takes its colour.
const VEILS_FAR := 4.2
const VEIL_NEAR := 1.3
## Morvane: where he comes out of the smoke, how fast he creeps, how long he stands the light, and how near he scares.
const LURKS := 6.5
const CREEPS := 2.2
const STANDS_LIGHT := 1.6
const SCARES := 1.75
const SMOKE := 1.0
## Mirello: how far from the middle he and his two reflections stand, shows to guess, changes of places in each of them
## and how long one takes, how long he bows first, and for how long light on one of them is the answer.
const STAGE := 2.7
const SHOWS := 3
const CHANGES: Array[int] = [3, 4, 5]
const CHANGE_TIME: Array[float] = [0.85, 0.72, 0.6]
const BOWS := 1.5
const ANSWER := 0.9
## Carmesine: how far her bats circle and how fast (faster with every course), how near one bites, how near her the
## table is, and how long she is only a swarm before she sits down elsewhere.
const BATS := 3
const BATS_FAR := 3.4
const BATS_PACE: Array[float] = [0.75, 0.95, 1.15]
const BITES := 0.8
const TABLE := 2.5
const SWARM := 1.3
## Tidara: how long she waits for a start, how fast she goes, how long her wave lasts and how near it carries, how much
## faster the keeper is on it, and how long they may be off it before the race is lost.
const READY := 1.6
const RACES := 6.6
const WAKE_LASTS := 2.1
const WAKE_WIDE := 1.5
const WAKE_PACE := 1.45
const PATIENT := 4.0
const PARCELS := 3
const DELIVERY := 40.0


class Creature:
	extends RefCounted
	var id := 0
	## A hero, or a skill card for a wisp.
	var card: StringName
	var wisp := false
	var home: Vector2
	var at: Vector2
	var before: Vector2
	var facing := Vector2.LEFT
	var mood := Mood.CALM
	var left := 0.0
	var goal: Vector2
	var pace := 0.0
	var alert := 0.0
	var progress := 0.0
	var lit := false
	## Seconds in the light without a rest (Perlok, Ignik).
	var dazzled := 0.0
	## Ashorn: beaten / already asked for a duel.
	var willing := false
	var asked := false
	## Ignik on the run: too fast for the light.
	var running := false
	## Velmo keeps away for a while after a theft or a fright.
	var rest := 0.0
	var turn := 0.0
	## Rootusk: the way of the charge; ZERO = none. `aiming` = stamps before it.
	var charge := Vector2.ZERO
	var aiming := 0.0
	var goal_way := Vector2.RIGHT
	## Umbrelle: where her shadow is.
	var shade := Vector2.ZERO
	var shade_before := Vector2.ZERO
	## Basalda: how hot the cauldron is, and how fast that changes.
	var heat := 0.25
	var warming := 0.0
	## Glimra: through how many crystals the light that reaches her has gone.
	var colours := 0
	## Tarkana: blows answered in a row. Ossandra: steps made. Benthra: notes answered. Aurelin: colours painted.
	var row := 0
	## Benthra: how long this note is, how long she has been singing it, and how long the light has answered.
	var tune := 0.0
	var voice := 0.0
	var answer := 0.0
	var listens := false
	## Aurelin: the colours he wants, one after another.
	var order: Array[int] = [0, 1, 2]

	func here() -> bool:
		return mood != Mood.SCANNED and mood != Mood.GONE


## The theatre of Mirello: three of them, and the first one is real.
class Stage:
	extends RefCounted
	var middle: Vector2
	var act := Act.WAIT
	var at: Array[Vector2] = []
	var before: Array[Vector2] = []
	## These two change places now, around the middle between them.
	var pair := Vector2i(0, 1)
	var from: Array[Vector2] = []
	var part := 0.0
	var way := 1.0
	var changes := 0
	## Which one the light is on, and for how long; the last answer.
	var lit := -1
	var held := 0.0
	var picked := -1
	var left := 0.0


## A piece of the ice that Rimvald brings to the pond.
class Floe:
	extends RefCounted
	var at: Vector2
	## 1 = safe, 0 = breaks.
	var strong := 1.0
	## Open water for so long.
	var broken := 0.0


## A crystal that Glimra put in the valley; the light that falls on it goes where it points.
class Prism:
	extends RefCounted
	const NOTHING := -1
	const HER := 99
	var at: Vector2
	var way := 0.0
	var turning := false
	## How far it has turned since it was touched.
	var turned := 0.0
	var touched := false
	## Which place in the line of light it has: 1, 2, 3; 0 = dark.
	var lit := 0
	## The crystal it points at, NOTHING or HER.
	var next := NOTHING
	var end: Vector2


class Bait:
	extends RefCounted
	var at: Vector2
	var left := 14.0


## The shape of this land; another kingdom (cyndra_sim.gd) has its own.
var half := HALF
var start := START
var ladder := LADDER
var pond := POND
var homes := PLACES
## Carried over something: one sees the keeper this high, and they cannot steer.
var air := 0.0

## What Fulmi lost, how much of it the keeper already has, and the time that is left.
var parcels: Array[Vector2] = []
var carried := 0
var clock := 0.0
## A hot track of Kettlo; INF = none.
var track := Vector2.INF

var at := START
var before := START
var facing := Vector2.DOWN
## Wanted direction, length up to 1.
var move := Vector2.ZERO
var quiet := false
var light_on := false
## Where the lantern should point; ZERO = at the nearest creature by itself.
var aim := Vector2.ZERO
var beam := Vector2.DOWN
var energy := ENERGY
## Used up; no light until RELIGHT.
var spent := false
## Seconds since the lantern last shone.
var rested := 0.0
## And for how long it has been shining now.
var shining := 0.0
## Aurelin: his three veils (green, blue, violet), and the colour the lantern has taken from one of them (-1 = none).
var veils: Array[Vector2] = []
var tint := -1
## Ossandra: where the next step is (INF = none), and how long it waits.
var dance := Vector2.INF
var beat := 0.0
var baits_left := BAITS
var noise := 0.0
var push := Vector2.ZERO
var creatures: Array[Creature] = []
var baits: Array[Bait] = []
## Only when Rimvald is here.
var floes: Array[Floe] = []
## Only when Mirello is here.
var stage: Stage
## The wave behind Tidara: x, y = where, z = how long it still lasts.
var wake: Array[Vector3] = []
## Only when Glimra is here.
var prisms: Array[Prism] = []
## x, y = middle, z = radius
var rocks: Array[Vector3] = []
var trees: Array[Vector3] = []
var bushes: Array[Vector3] = []
## Old lamps that fill the lantern at once: x, y; z = 1 when burning, less when gathering light again.
var lamps: Array[Vector3] = []
var time := 0.0
var events: Array[Dictionary] = []
## What the lantern follows by itself; kept as long as it shines.
var _target: Creature
var _dice := RandomNumberGenerator.new()


## `heroes` and `wisps` = cards that can be met this time.
func _init(heroes: Array[StringName], wisps: Array[StringName], random_seed := 0) -> void:
	_dice.seed = random_seed if random_seed else randi()
	_build()
	at = start
	before = start
	for id: StringName in heroes:
		_creature(id, _home(id))
		if id == &"fulmi":
			_lose_parcels()
		elif id == &"rimvald":
			_freeze_pond()
		elif id == &"sirrok":
			creatures[-1].left = BASKS
		elif id == &"glimra":
			_set_prisms(creatures[-1])
		elif id == &"aurelin":
			_hang_veils(creatures[-1])
		elif id == &"mirello":
			_set_stage(creatures[-1])
	for id: StringName in wisps:
		_creature(id, _free_spot(9.0)).wisp = true


func _home(id: StringName) -> Vector2:
	if homes.has(id):
		return homes[id]
	if id in [&"rimvald", &"benthra"]:
		return Vector2(pond.x, pond.y)
	return _clearing() if id in [&"glimra", &"ossandra", &"tarkana", &"aurelin", &"mirello", &"carmesine"] else _free_spot(15.0)


func _build() -> void:
	# the land is always the same, only its guests change
	rocks = [Vector3(0, -3.6, 2.4), Vector3(18.5, -15.5, 1.7), Vector3(26.5, -13.5, 2.0), Vector3(25.5, -6.5, 1.3), Vector3(17.0, -7.5, 1.2),
		Vector3(11.5, -3.0, 1.4), Vector3(-10.5, -5.5, 1.3), Vector3(-13.0, 4.5, 1.5), Vector3(8.5, 6.5, 1.1), Vector3(-7.5, -16.0, 1.5),
		Vector3(9.5, -17.5, 1.4), Vector3(27.5, 3.0, 1.6), Vector3(-29.0, -3.0, 1.8), Vector3(5.0, 18.0, 1.2),
		Vector3(3.0, 11.2, 1.0), Vector3(12.5, 17.2, 1.1)]
	bushes = [Vector3(-4.5, -9.5, 1.7), Vector3(6.5, -10.5, 1.7), Vector3(16.5, -11.5, 1.4), Vector3(12.0, 12.5, 1.7), Vector3(-14.5, -9.0, 1.6),
		Vector3(-9.5, 12.0, 1.6), Vector3(-19.5, 11.5, 1.6), Vector3(24.0, 4.0, 1.5)]
	lamps = [Vector3(-12.5, 0.0, 1), Vector3(13.0, 3.0, 1)]
	var fixed := RandomNumberGenerator.new()
	fixed.seed = 4
	for i: int in 400:
		if trees.size() >= 46:
			break
		var spot := Vector2(fixed.randf_range(-1, 1), fixed.randf_range(-1, 1)) * (half - Vector2.ONE)
		var ok := spot.distance_to(start) > 6.0 and spot.distance_to(Vector2(pond.x, pond.y)) > pond.z + 1.5
		for home: Vector2 in homes.values():
			ok = ok and spot.distance_to(home) > 5.5
		for list: Array[Vector3] in [rocks, bushes, lamps, trees]:
			for o: Vector3 in list:
				ok = ok and spot.distance_to(Vector2(o.x, o.y)) > o.z + 2.2
		if ok:
			trees.append(Vector3(spot.x, spot.y, 0.45))


func _creature(id: StringName, home: Vector2) -> Creature:
	var c := Creature.new()
	c.id = creatures.size()
	c.card = id
	c.home = home
	c.at = home
	c.before = home
	c.goal = home
	c.shade = home + Vector2(SHADE_FAR, 0)
	c.shade_before = c.shade
	c.turn = _dice.randf() * TAU
	creatures.append(c)
	return c


func _lose_parcels() -> void:
	parcels.clear()
	carried = 0
	clock = 0.0
	while parcels.size() < PARCELS:
		var spot := keep_in(_free_spot(8.0), 0.9, true)
		if parcels.all(func(other: Vector2) -> bool: return other.distance_to(spot) > 9.0) or _dice.randf() < 0.02:
			parcels.append(spot)


## A place with room for her crystals; trees that would stand in the light were never there.
func _clearing() -> Vector2:
	var far := PRISMS_FAR + 1.5
	for i: int in 300:
		var spot := _free_spot(13.0).clamp(-half + Vector2.ONE * far, half - Vector2.ONE * far)
		if spot.distance_to(Vector2(pond.x, pond.y)) > pond.z + far and spot.distance_to(start) > 10.0 and (rocks + lamps).all(func(o: Vector3) -> bool: return spot.distance_to(Vector2(o.x, o.y)) > o.z + far):
			trees = trees.filter(func(o: Vector3) -> bool: return spot.distance_to(Vector2(o.x, o.y)) > far)
			return spot
	trees = trees.filter(func(o: Vector3) -> bool: return Vector2(-21, 0).distance_to(Vector2(o.x, o.y)) > far)
	return Vector2(-21, 0)


func _set_prisms(c: Creature) -> void:
	var from := _dice.randf() * TAU
	for i: int in PRISMS:
		var prism := Prism.new()
		prism.at = c.at + Vector2.from_angle(from + i * TAU / PRISMS + _dice.randf_range(-0.2, 0.2)) * PRISMS_FAR
		prism.way = (prism.at - c.at).angle() + _dice.randf_range(-0.8, 0.8)  # away from everything
		prisms.append(prism)


## Touched crystals turn until they point at something; then the light is led through them.
func _step_prisms(c: Creature) -> void:
	for prism: Prism in prisms:
		var near := at.distance_to(prism.at) < (TOUCH if not prism.touched else TOUCH + 0.4)
		if near and not prism.touched:
			prism.turning = true
			prism.turned = 0.0
			_tell("prism_turns", {"at": prism.at})
		prism.touched = near
		if prism.turning:
			prism.way += PRISM_TURN * STEP
			prism.turned += PRISM_TURN * STEP
		prism.next = Prism.NOTHING
		prism.end = prism.at + Vector2.from_angle(prism.way) * PRISMS_FAR * 1.5
		prism.lit = 0
		for i: int in prisms.size() + 1:
			var goal := c.at if i == prisms.size() else prisms[i].at
			if goal == prism.at or absf(angle_difference((goal - prism.at).angle(), prism.way)) > POINTS or (prism.turning and prism.turned < POINTS * 3.0):
				continue
			if prism.turning:
				prism.turning = false
				prism.way = (goal - prism.at).angle()
				_tell("prism_points", {"at": prism.at, "her": i == prisms.size()})
			prism.next = Prism.HER if i == prisms.size() else i
			prism.end = goal
	c.colours = 0
	for first: Prism in prisms:
		if not shines_on(first.at):
			continue
		var prism := first
		var gone: Array[Prism] = []
		while prism not in gone:
			gone.append(prism)
			prism.lit = maxi(prism.lit, gone.size())
			if prism.next == Prism.HER:
				c.colours = maxi(c.colours, gone.size())
			if prism.next in [Prism.HER, Prism.NOTHING]:
				break
			prism = prisms[prism.next]


## Waits for somebody who can show her something beautiful.
func _glimra(c: Creature) -> void:
	c.pace = 0.0
	c.goal = c.at
	_step_prisms(c)
	var look := at - c.at
	for prism: Prism in prisms:
		if prism.lit and prism.next == Prism.HER:
			look = prism.at - c.at
	c.facing = Vector2.from_angle(rotate_toward(c.facing.angle(), look.angle(), 5.0 * STEP))


## Too lazy to run away: lies for a while, then goes under the sand to another warm place. A trace shows the way.
func _sirrok(c: Creature) -> void:
	if c.running:
		c.pace = BURROWS
		if c.at.distance_to(c.goal) < 0.4 or c.left <= 0.0:
			c.running = false
			c.goal = c.at
			c.left = BASKS
			_tell("surface", {"at": c.at})
			if at.distance_to(c.at) < 1.6:
				push = (at - c.at if at != c.at else Vector2.RIGHT).normalized() * 12.0
		return
	c.pace = 0.0
	c.goal = c.at
	if at.distance_to(c.at) > REACH + 1.0:  # nobody there: why hurry
		c.left = maxf(c.left, BASKS * 0.6)
	elif c.left <= 0.0:
		var way := (c.at - at).normalized().rotated(_dice.randf_range(-1.1, 1.1))
		for i: int in 12:
			var to := c.at + way * BURROWS_FAR
			if absf(to.x) < half.x - 1.5 and absf(to.y) < half.y - 1.5 and to.distance_to(Vector2(pond.x, pond.y)) > pond.z + 1.0 and keep_in(to, 0.8, false).distance_to(to) < 0.1:
				break
			way = way.rotated(0.53)
		c.goal = keep_in((c.at + way * BURROWS_FAR).clamp(-half + Vector2.ONE, half - Vector2.ONE), 0.8, false)
		c.running = true
		c.left = 3.5
		_tell("burrow", {"at": c.at, "to": c.goal})


## An honest sparring: she says when she will strike; a flash in her eyes at the last moment beats her.
func _tarkana(c: Creature) -> void:
	var to := at - c.at
	var far := to.length()
	c.goal = c.at
	c.dazzled = maxf(0.0, c.dazzled - STEP)
	c.facing = Vector2.from_angle(rotate_toward(c.facing.angle(), to.angle(), 7.0 * STEP))
	if c.aiming > 0.0:
		c.pace = 0.0
		c.aiming -= STEP
		if far > SPAR_NEAR + 3.0:  # who steps back does not lose, only waits
			c.aiming = 0.0
			c.left = 1.0
		elif c.aiming <= 0.0:
			_spar(c, c.lit and shining <= BLINK)
		return
	if far > 9.0 or c.dazzled > 0.0:
		return
	if far > SPAR_NEAR:
		c.goal = at - to.normalized() * (SPAR_NEAR - 0.3)
		c.pace = 3.4
	elif c.left <= 0.0:
		c.aiming = _dice.randf_range(1.15, 1.9)
		_tell("swings", {"at": c.at})


func _spar(c: Creature, flashed: bool) -> void:
	c.left = 1.3
	if flashed:
		c.row += 1
		c.dazzled = 0.9
		_tell("parried", {"at": c.at, "count": c.row})
	else:
		push = (at - c.at).normalized() * 17.0
		_tell("punched", {"at": at, "early": light_on, "had": c.row})
		c.row = 0
	c.progress = float(c.row) / SPARS
	if c.row >= SPARS:
		_won(c)


## She leads: one step after another lights up around her.
func _ossandra(c: Creature) -> void:
	c.pace = 0.0
	c.goal = c.at
	var far := at.distance_to(c.at)
	c.turn += STEP * (2.2 if dance.is_finite() else 0.5)
	c.facing = Vector2.from_angle(c.turn)
	if far > 9.0:
		dance = Vector2.INF
		return
	if not dance.is_finite():
		if c.left <= 0.0 and far < 7.0:
			_next_step(c)
		return
	beat -= STEP
	if at.distance_to(dance) < ON_STEP:
		c.row += 1
		c.progress = float(c.row) / STEPS
		_tell("step_made", {"at": dance, "count": c.row})
		if c.row >= STEPS:
			_won(c)
		else:
			_next_step(c)
	elif beat <= 0.0:
		_tell("step_missed", {"at": dance})
		c.row = maxi(0, c.row - 1)
		c.progress = float(c.row) / STEPS
		dance = Vector2.INF
		c.left = 0.9


func _next_step(c: Creature) -> void:
	var from := (at - c.at).angle()
	dance = c.at + Vector2.from_angle(from + _dice.randf_range(0.9, 1.7) * (1.0 if _dice.randf() < 0.65 else -1.0)) * DANCE_FAR
	beat = BEAT


## She sings a note, and the light has to answer with one as long.
func _benthra(c: Creature) -> void:
	c.pace = 0.0
	c.goal = c.at
	var far := at.distance_to(c.at)
	c.facing = Vector2.from_angle(rotate_toward(c.facing.angle(), (at - c.at).angle(), 3.0 * STEP))
	if far > REACH + 0.5:
		c.tune = 0.0
		c.listens = false
		return
	if c.tune <= 0.0:
		if c.left <= 0.0:
			c.tune = _dice.randf_range(NOTE_LONG.x, NOTE_LONG.y)
			c.voice = 0.0
			c.answer = 0.0
			_tell("sings", {"at": c.at, "long": c.tune})
	elif not c.listens:
		c.voice += STEP
		if c.voice >= c.tune:
			c.listens = true
			c.asked = false
			c.left = LISTENS
	elif not c.asked:  # the lantern has to be dark first
		c.asked = not light_on
	elif light_on:
		c.answer += STEP
		if c.answer > c.tune + IN_TUNE:
			_answered(c, false)
	elif c.answer > 0.0:
		_answered(c, absf(c.answer - c.tune) <= IN_TUNE)
	elif c.left <= 0.0:
		_answered(c, false)


func _answered(c: Creature, well: bool) -> void:
	c.row = c.row + 1 if well else maxi(0, c.row - 1)
	c.progress = float(c.row) / NOTES
	_tell("in_tune" if well else "false_note", {"at": c.at, "count": c.row, "off": c.answer - c.tune, "sung": c.answer > 0.0})
	c.tune = 0.0
	c.listens = false
	c.asked = false
	c.left = 1.1
	if c.row >= NOTES:
		_won(c)


func _hang_veils(c: Creature) -> void:
	var from := _dice.randf() * TAU
	for i: int in 3:
		veils.append(c.at + Vector2.from_angle(from + i * TAU / 3.0) * VEILS_FAR)
	for i: int in [2, 1]:  # the colours he wants, in any order
		var other := _dice.randi_range(0, i)
		var had := c.order[i]
		c.order[i] = c.order[other]
		c.order[other] = had


## He stands for his own portrait: light in the colour he wants, three times.
func _aurelin(c: Creature) -> void:
	c.pace = 0.0
	c.goal = c.at
	for i: int in veils.size():
		if tint != i and at.distance_to(veils[i]) < VEIL_NEAR:
			tint = i
			_tell("dipped", {"at": veils[i], "tint": i})
	if c.row >= c.order.size() or not c.lit or tint != c.order[c.row]:
		return
	c.progress += STEP / NEEDS[c.card]
	if c.progress >= (c.row + 1.0) / c.order.size():
		_tell("painted", {"at": c.at, "tint": tint})
		c.row += 1
		c.progress = float(c.row) / c.order.size()
		tint = -1
		if c.row >= c.order.size():
			_won(c)


func _set_stage(c: Creature) -> void:
	stage = Stage.new()
	stage.middle = c.at
	for i: int in 3:
		stage.at.append(c.at + Vector2.from_angle(PI * 0.5 + i * TAU / 3.0) * STAGE)
	stage.before = stage.at.duplicate()
	c.at = stage.at[0]
	c.before = c.at


## Three cups and a ball, only that the ball is an actor: watch him, then shine on the right one.
func _mirello(c: Creature) -> void:
	c.pace = 0.0
	stage.before = stage.at.duplicate()
	stage.left = maxf(0.0, stage.left - STEP)
	var watched := at.distance_to(stage.middle) < REACH + 2.0
	match stage.act:
		Act.WAIT:
			if watched and stage.left <= 0.0:
				stage.act = Act.BOW
				stage.left = BOWS
				_tell("bows", {"at": stage.at[0]})
		Act.BOW:
			if stage.left <= 0.0:
				stage.act = Act.CHANGE
				stage.changes = CHANGES[c.row]
				_change_places()
		Act.CHANGE:
			stage.part = minf(1.0, stage.part + STEP / CHANGE_TIME[c.row])
			var middle := (stage.from[0] + stage.from[1]) * 0.5
			var turn := smoothstep(0.0, 1.0, stage.part) * PI * stage.way
			stage.at[stage.pair.x] = middle + (stage.from[0] - middle).rotated(turn)
			stage.at[stage.pair.y] = middle + (stage.from[1] - middle).rotated(turn)
			if stage.part >= 1.0:
				stage.changes -= 1
				if stage.changes > 0:
					_change_places()
				else:
					stage.act = Act.GUESS
					stage.held = 0.0
		Act.GUESS:
			_wait_for_answer(c)
			if not watched and at.distance_to(stage.middle) > REACH + 6.0:  # nobody plays to an empty house
				stage.act = Act.WAIT
		Act.END:
			if stage.left <= 0.0:
				if c.row >= SHOWS:
					_won(c)
					return
				stage.act = Act.WAIT
				stage.left = 0.3
	c.at = stage.at[0]
	c.goal = c.at
	c.facing = (at - c.at).normalized()


func _change_places() -> void:
	var first := 0 if _dice.randf() < 0.55 else 1
	var other: int = [_dice.randi_range(1, 2), 2][first]
	stage.pair = Vector2i(first, other)
	stage.from = [stage.at[first], stage.at[other]]
	stage.part = 0.0
	stage.way = 1.0 if _dice.randf() < 0.5 else -1.0
	_tell("change", {"at": (stage.from[0] + stage.from[1]) * 0.5})


func _wait_for_answer(c: Creature) -> void:
	var best := -1
	for i: int in 3:  # the one nearest to the middle of the light
		if shines_on(stage.at[i]) and (best < 0 or absf(beam.angle_to(stage.at[i] - at)) < absf(beam.angle_to(stage.at[best] - at))):
			best = i
	stage.held = stage.held + STEP if best >= 0 and best == stage.lit else 0.0
	stage.lit = best
	if stage.held < ANSWER:
		return
	stage.picked = best
	stage.act = Act.END
	stage.left = 1.3
	stage.held = 0.0
	stage.lit = -1
	c.row = c.row + 1 if best == 0 else maxi(0, c.row - 1)
	c.progress = float(c.row) / SHOWS
	_tell("unmasked" if best == 0 else "only_glass", {"at": stage.at[best], "real": stage.at[0], "count": c.row})


## Creeps nearer as long as nobody shines on him; in the light he stands, but soon he is somewhere else.
func _morvane(c: Creature) -> void:
	c.pace = 0.0
	c.goal = c.at
	if c.running:  # only smoke
		if c.left <= 0.0:
			c.running = false
			c.dazzled = 0.0
			_tell("eyes", {"at": c.at})
		return
	var to := at - c.at
	c.facing = to.normalized()
	if c.lit:
		c.dazzled += STEP
		if c.dazzled > STANDS_LIGHT:
			_into_smoke(c)
	elif to.length() < SCARES:
		push = to.normalized() * 15.0
		energy *= 0.75
		c.progress = maxf(0.0, c.progress - 0.2)
		_tell("scares", {"at": at})
		_into_smoke(c)
	elif to.length() < 11.0:
		c.goal = at
		c.pace = CREEPS


func _into_smoke(c: Creature) -> void:
	_tell("into_smoke", {"at": c.at})
	c.running = true
	c.left = SMOKE
	var from := (c.at - at).angle()
	for i: int in 12:
		var spot := at + Vector2.from_angle(from + _dice.randf_range(1.3, 3.1) * (1.0 if _dice.randf() < 0.5 else -1.0)) * LURKS
		c.at = keep_in(spot, 0.7, false)
		if c.at.distance_to(spot) < 0.1:
			break
	c.before = c.at
	c.goal = c.at


## Nineteen floes: one in the middle and two rings.
## Where her bats are now.
func bats(c: Creature) -> Array[Vector2]:
	var out: Array[Vector2] = []
	for i: int in BATS:
		out.append(c.at + Vector2.from_angle(c.turn + i * TAU / BATS) * BATS_FAR)
	return out


## The only one who does not want light: dinner is in the dark, behind a ring of bats. Three courses, each at another table.
func _carmesine(c: Creature) -> void:
	c.pace = 0.0
	c.goal = c.at
	c.rest = maxf(0.0, c.rest - STEP)
	if c.running:
		if c.left <= 0.0:
			c.running = false
			_tell("sits_down", {"at": c.at})
		return
	c.turn += STEP * BATS_PACE[mini(c.row, 2)]
	c.facing = (at - c.at).normalized() if at.distance_to(c.at) > 0.1 else c.facing
	if c.lit:
		_tell("too_bright", {"at": c.at})
		c.progress = maxf(c.row / 3.0, c.progress - 0.15)
		_as_bats(c)
		return
	if at.distance_to(c.at) < TABLE + 1.6 and c.rest <= 0.0:
		for bat: Vector2 in bats(c):
			if bat.distance_to(at) < BITES:
				c.rest = 1.2
				push = (at - c.at).normalized() * 13.0
				c.progress = maxf(c.row / 3.0, c.progress - 0.06)
				_tell("bitten", {"at": at})
				return
	if at.distance_to(c.at) < TABLE and not light_on and c.rest <= 0.0:
		c.progress += STEP / NEEDS[c.card]
		if c.progress >= 1.0:
			_won(c)
		elif c.progress >= (c.row + 1) / 3.0:
			c.row += 1
			_tell("course", {"at": c.at, "count": c.row})
			_as_bats(c)


func _as_bats(c: Creature) -> void:
	c.running = true
	c.left = SWARM
	for i: int in 60:
		var spot := keep_in(c.at + Vector2.from_angle(_dice.randf() * TAU) * _dice.randf_range(7.0, 9.0), BATS_FAR * 0.5, false)
		if spot.distance_to(at) > 6.0 and absf(spot.x) < half.x - 3.0 and absf(spot.y) < half.y - 3.0 and spot.distance_to(Vector2(pond.x, pond.y)) > pond.z and (rocks + trees).all(func(o: Vector3) -> bool: return spot.distance_to(Vector2(o.x, o.y)) > o.z + 2.2):
			c.at = spot
			break
	c.home = c.at


func on_wake(spot: Vector2) -> bool:
	return wake.any(func(w: Vector3) -> bool: return Vector2(w.x, w.y).distance_to(spot) < WAKE_WIDE)


## A race: who stays on the wave behind her is as fast as she is.
func _tidara(c: Creature) -> void:
	for i: int in range(wake.size() - 1, -1, -1):
		wake[i].z -= STEP
		if wake[i].z <= 0.0:
			wake.remove_at(i)
	var far := at.distance_to(c.at)
	c.goal = c.at
	c.pace = 0.0
	if not c.running:
		if c.aiming > 0.0:
			c.aiming -= STEP
			if c.aiming <= 0.0:
				c.running = true
				c.rest = 0.0
				c.goal_way = (c.at - at).normalized().rotated(_dice.randf_range(-0.7, 0.7))
				_tell("race", {"at": c.at})
		elif far < 5.5 and c.left <= 0.0:
			c.aiming = READY
			_tell("ready", {"at": c.at})
		return
	# wide turns, and away from the edges, rocks and trees
	c.turn += STEP * _dice.randf_range(0.5, 1.5)
	var wish := c.goal_way.rotated(sin(c.turn * 1.3) * 1.1)
	var edge := (c.at / half).abs()
	if maxf(edge.x, edge.y) > 0.7:
		wish += (-c.at / half) * 3.0 * (maxf(edge.x, edge.y) - 0.5)
	for list: Array[Vector3] in [rocks, trees]:
		for o: Vector3 in list:
			var off := c.at - Vector2(o.x, o.y)
			if off.length() < o.z + 3.2 and off.dot(c.goal_way) < 0.0:
				wish += off.normalized() * 1.6 * (o.z + 3.2 - off.length())
	c.goal_way = Vector2.from_angle(rotate_toward(c.goal_way.angle(), wish.angle(), 2.1 * STEP))
	c.goal = c.at + c.goal_way
	c.pace = RACES * (1.0 if far < 6.0 else 0.8)  # she likes company
	if wake.is_empty() or Vector2(wake[-1].x, wake[-1].y).distance_to(c.at) > 0.5:
		wake.append(Vector3(c.at.x, c.at.y, WAKE_LASTS))
	if on_wake(at):
		if c.rest > 0.4:
			_tell("on_wave", {"at": at})
		c.rest = 0.0
		c.progress += STEP / NEEDS[c.card]
		if c.progress >= 1.0:
			_won(c)
	else:
		c.rest += STEP
		if c.rest > PATIENT:
			c.running = false
			c.left = 1.5
			c.progress = maxf(0.0, c.progress - 0.25)
			_tell("race_lost", {"at": c.at})


func _freeze_pond() -> void:
	var middle := Vector2(pond.x, pond.y)
	for ring: int in 3:
		for i: int in maxi(1, ring * 6):
			var floe := Floe.new()
			floe.at = middle + Vector2.from_angle(i * TAU / maxi(1, ring * 6) + ring * 0.26) * ring * 2.45
			floes.append(floe)


## The floe under this spot, or null on dry land.
func floe_at(spot: Vector2) -> Floe:
	if floes.is_empty() or spot.distance_to(Vector2(pond.x, pond.y)) > pond.z - 0.1:
		return null
	var best := floes[0]
	for floe: Floe in floes:
		if floe.at.distance_to(spot) < best.at.distance_to(spot):
			best = floe
	return best


func _step_ice(pace: float) -> void:
	var under := floe_at(at)
	for floe: Floe in floes:
		if floe.broken > 0.0:
			floe.broken -= STEP
			if floe.broken <= 0.0:
				floe.strong = 0.6
		elif floe != under:
			floe.strong = minf(1.0, floe.strong + FREEZING * STEP)
	if under == null or push.length() > 4.0:
		return
	if under.broken <= 0.0:
		var had := under.strong
		under.strong -= (WEIGHT + (MELTING if light_on else 0.0) + (STAMPING if pace > QUIET_SPEED + 0.05 else 0.0)) * STEP
		if had >= CRACKS and under.strong < CRACKS:
			_tell("ice_cracks", {"at": under.at})
	if under.strong <= 0.0 or under.broken > 0.0:
		under.strong = 0.0
		under.broken = OPEN_WATER
		var out := at - Vector2(pond.x, pond.y)
		push = (out.normalized() if out.length() > 0.3 else Vector2.LEFT) * 21.0
		energy = maxf(0.0, energy - ENERGY * 0.2)
		for c: Creature in creatures:
			if c.card == &"rimvald" and c.here():
				c.progress *= 0.7
		_tell("ice_broke", {"at": under.at})


func leave_track() -> void:
	track = keep_in(_free_spot(14.0), 0.9, true)


func has(id: StringName) -> bool:
	return creatures.any(func(c: Creature) -> bool: return c.card == id and c.here())


func take_events() -> Array[Dictionary]:
	var out := events
	events = []
	return out


func step() -> void:
	time += STEP
	_step_keeper()
	for bait: Bait in baits:
		bait.left -= STEP
	baits = baits.filter(func(b: Bait) -> bool: return b.left > 0.0)
	for c: Creature in creatures:
		if c.here():
			_step_creature(c)


func _step_keeper() -> void:
	before = at
	var pace := minf(move.length(), 1.0) * SPEED
	if quiet:
		pace = minf(pace, QUIET_SPEED)
	if on_wake(at):
		pace *= WAKE_PACE
	if pace > 0.2:
		facing = move.normalized()
	at = keep_in(at + (move.normalized() * pace + push) * STEP, BODY, true)
	push = push.move_toward(Vector2.ZERO, 40.0 * STEP)
	if not floes.is_empty():
		_step_ice(pace)
	noise = 0.0 if pace < 0.2 else (1.4 if pace <= QUIET_SPEED + 0.05 else lerpf(3.0, 8.0, inverse_lerp(QUIET_SPEED, SPEED, pace)))
	if at.distance_to(Vector2(pond.x, pond.y)) < pond.z:
		noise *= 1.5
	if in_bush():
		noise *= 0.5
	for i: int in lamps.size():
		if lamps[i].z < 1.0:
			lamps[i].z = minf(1.0, lamps[i].z + STEP / LAMP_REST)
		elif at.distance_to(Vector2(lamps[i].x, lamps[i].y)) < 2.0 and energy < ENERGY - 1.0:
			lamps[i].z = 0.0
			energy = ENERGY
			spent = false
			_tell("lamp", {"at": Vector2(lamps[i].x, lamps[i].y)})
	for spot: Vector2 in parcels.duplicate():
		if at.distance_to(spot) < 1.5:
			parcels.erase(spot)
			carried += 1
			if carried == 1:
				clock = DELIVERY
			_tell("parcel", {"at": spot, "count": carried})
	if clock > 0.0 and carried < PARCELS:
		clock -= STEP
		if clock <= 0.0:
			_lose_parcels()
			_tell("late", {})
	if at.distance_to(track) < 1.6:
		_tell("track", {"at": track})
		track = Vector2.INF
	var wanted := aim
	if wanted == Vector2.ZERO:
		if not light_on or _target == null or not _target.here() or not _shows(_target) or _target.at.distance_to(at) > REACH + 3.0:
			_target = _choose()
		wanted = _target.at - at if _target else facing
		var thing := _thing_to_light()
		if thing.is_finite() and (_target == null or thing.distance_to(at) < _target.at.distance_to(at)):
			wanted = thing - at
			_target = null
		if _target and _target.card == &"glimra":  # by itself the lantern looks for a crystal, not for her
			var best := INF
			for prism: Prism in prisms:
				if prism.at.distance_to(at) < best:
					best = prism.at.distance_to(at)
					wanted = prism.at - at
		elif _target and _target.card == &"mirello":  # nor does it know which one is real: it takes the one the keeper looks at
			var best := INF
			for spot: Vector2 in stage.at:
				var worth := spot.distance_to(at) + absf(facing.angle_to(spot - at)) * 4.0
				if worth < best:
					best = worth
					wanted = spot - at
	beam = Vector2.from_angle(rotate_toward(beam.angle(), wanted.angle(), TURN * STEP))
	if light_on:
		rested = 0.0
		shining += STEP
		energy = maxf(0.0, energy - STEP)
		if energy <= 0.0:
			light_on = false
			spent = true
			_tell("dark", {})
	else:
		rested += STEP
		shining = 0.0
		if rested > REST:
			energy = minf(ENERGY, energy + (WAKE + GROWTH * (rested - REST)) * STEP)
		if energy >= ENERGY * RELIGHT:
			spent = false


func in_bush() -> bool:
	for bush: Vector3 in bushes:
		if at.distance_to(Vector2(bush.x, bush.y)) < bush.z:
			return true
	return false


## Morvane is not found by the lantern itself: first somebody has to turn to him.
func _shows(c: Creature) -> bool:
	return c.card != &"morvane" or (not c.running and absf(facing.angle_to(c.at - at)) < 1.1)


## The nearest one, rather in front of the keeper than behind, rather a hero than a wisp.
func _choose() -> Creature:
	var best: Creature = null
	var least := INF
	for c: Creature in creatures:
		var to := c.at - at
		if c.here() and to.length() < REACH + 3.0 and _shows(c):
			var worth := to.length() + absf(facing.angle_to(to)) * 1.5 + (2.0 if c.wisp else 0.0)
			if worth < least:
				least = worth
				best = c
	return best


func nearest(within: float) -> Creature:
	var best: Creature = null
	for c: Creature in creatures:
		if c.here() and c.at.distance_to(at) < within:
			within = c.at.distance_to(at)
			best = c
	return best


func light(on: bool) -> void:
	light_on = on and not spent


## Throws bait where the keeper looks, or towards the nearest creature.
func throw_bait(way := Vector2.ZERO) -> bool:
	if baits_left <= 0:
		return false
	if way == Vector2.ZERO:
		var near := nearest(18.0)
		way = near.at - at if near else facing
	baits_left -= 1
	var bait := Bait.new()
	bait.at = keep_in(at + way.limit_length(1.0).normalized() * BAIT_THROW, 0.6, false)
	baits.append(bait)
	_tell("bait", {"at": bait.at})
	return true


func is_lit(c: Creature) -> bool:
	return shines_on(c.at)


func shines_on(spot: Vector2) -> bool:
	var to := spot - at
	var far := to.length()
	if not light_on or far > REACH:
		return false
	if absf(beam.angle_to(to)) > WIDE + asin(clampf(0.6 / maxf(far, 0.6), 0.0, 1.0)):
		return false
	for rock: Vector3 in rocks:
		if Geometry2D.get_closest_point_to_segment(Vector2(rock.x, rock.y), at, spot).distance_to(Vector2(rock.x, rock.y)) < rock.z * 0.8:
			return false
	return true


## Can light do anything to it now?
func open(c: Creature) -> bool:
	if c.wisp:
		return true
	if c.card in [&"zgliszcz", &"kettlo"]:
		return c.willing
	if c.card == &"umbrelle":
		return shines_on(c.shade)
	if c.card == &"glimra":
		return c.colours >= PRISMS
	if c.card in [&"tarkana", &"ossandra", &"benthra", &"aurelin", &"mirello", &"carmesine", &"tidara"]:  # light alone is not what they came for
		return false
	if c.card == &"rimvald":
		return at.distance_to(c.at) < ICE_NEAR
	return not c.running and c.mood != Mood.HIDE and c.mood != Mood.AWAKE


func keep_in(spot: Vector2, body: float, bodies: bool) -> Vector2:
	for list: Array[Vector3] in [rocks, trees]:
		for o: Vector3 in list:
			var off := spot - Vector2(o.x, o.y)
			if off.length() < o.z + body:
				spot = Vector2(o.x, o.y) + (off.normalized() if off.length() > 0.01 else Vector2.RIGHT) * (o.z + body)
	if bodies:
		for prism: Prism in prisms:
			var off := spot - prism.at
			if off.length() < 0.6 + body and off.length() > 0.01:
				spot = prism.at + off.normalized() * (0.6 + body)
		if stage:
			for mask: Vector2 in stage.at:
				var off := spot - mask
				if off.length() < body + 0.7 and off.length() > 0.01:
					spot = mask + off.normalized() * (body + 0.7)
		for c: Creature in creatures:
			var off := spot - c.at
			if c.here() and not c.wisp and not (c.card in [&"sirrok", &"morvane", &"carmesine", &"tidara"] and c.running) and off.length() < body + 0.7 and off.length() > 0.01:
				spot = c.at + off.normalized() * (body + 0.7)
	return spot.clamp(-half, half)


func _step_creature(c: Creature) -> void:
	c.before = c.at
	c.lit = is_lit(c)
	c.left = maxf(0.0, c.left - STEP)
	c.pace = 1.4
	if c.mood == Mood.FLEE:
		c.pace = 9.5
		if c.left <= 0.0 or c.at.distance_to(c.goal) < 0.5:
			c.mood = Mood.CALM
			c.alert = 0.0
			c.goal = c.at
			c.left = 2.5
	elif c.wisp:
		_wisp(c)
	else:
		match c.card:
			&"iskrak": _iskrak(c)
			&"szkwalia": _szkwalia(c)
			&"glazomir": _glazomir(c)
			&"perlosz": _perlosz(c)
			&"switka": _switka(c)
			&"zgliszcz", &"kettlo": _guardian(c)
			&"velmo": _velmo(c)
			&"fulmi": _fulmi(c)
			&"rootusk": _rootusk(c)
			&"umbrelle": _umbrelle(c)
			&"basalda": _basalda(c)
			&"rimvald": _rimvald(c)
			&"glimra": _glimra(c)
			&"sirrok": _sirrok(c)
			&"tarkana": _tarkana(c)
			&"ossandra": _ossandra(c)
			&"benthra": _benthra(c)
			&"aurelin": _aurelin(c)
			&"morvane": _morvane(c)
			&"mirello": _mirello(c)
			&"carmesine": _carmesine(c)
			&"tidara": _tidara(c)
	var to := c.goal - c.at
	if to.length() > 0.1 and c.pace > 0.0:
		c.at = _walk(c, c.at + to.limit_length(c.pace * STEP))
		c.facing = to.normalized()
	elif (c.lit and c.dazzled <= 0.0) or c.mood == Mood.AWAKE or c.asked or c.aiming > 0.0:
		c.facing = (at - c.at).normalized()
	if (cooks(c) if c.card == &"basalda" else c.colours > 0 if c.card == &"glimra" else c.lit) and open(c) and c.mood != Mood.FLEE:
		c.progress += STEP / (WISP_NEEDS if c.wisp else NEEDS[c.card])
		if c.progress >= 1.0:
			_won(c)
	elif c.card not in [&"perlosz", &"sirrok", &"tarkana", &"ossandra", &"benthra", &"aurelin", &"morvane", &"mirello", &"carmesine", &"tidara"]:
		c.progress = maxf(0.0, c.progress - 0.05 * STEP)


## Where a creature gets to when it wants to be at `next`.
func _walk(c: Creature, next: Vector2) -> Vector2:
	return next.clamp(-half, half) if c.wisp or c.card == &"switka" else keep_in(next, 0.6, false)


## Something else than a creature that the lantern should find by itself, or INF.
func _thing_to_light() -> Vector2:
	return Vector2.INF


## What the keeper stands by, for the sign at the top: {"title", "words", "color"} or {}.
func thing_near() -> Dictionary:
	return {}


func _won(c: Creature) -> void:
	c.progress = 1.0
	c.mood = Mood.SCANNED
	dance = Vector2.INF
	if c.card == &"rimvald":  # the pond thaws without him
		floes.clear()
	elif c.card == &"glimra":  # she takes them along
		prisms.clear()
	elif c.card == &"aurelin":
		veils.clear()
		tint = -1
	elif c.card == &"mirello":
		stage = null
	elif c.card == &"tidara":
		wake.clear()
	_tell("scanned", {"who": c.id, "card": c.card, "at": c.at})


## Loudness that reaches it: 0 = nothing, 1 = right beside it.
func _hears(c: Creature, ears: float) -> float:
	var far := c.at.distance_to(at)
	return clampf(1.0 - far / (noise * ears), 0.0, 1.0) if noise > 0.0 and far < noise * ears else 0.0


func _wary(c: Creature, danger: float) -> bool:
	c.alert = clampf(c.alert + danger * STEP if danger > 0.0 else c.alert - 0.35 * STEP, 0.0, 1.0)
	return c.alert >= 1.0


func _run_away(c: Creature, far := 11.0) -> void:
	c.mood = Mood.FLEE
	c.left = 2.5
	c.progress *= 0.6
	var way := (c.at - at).normalized().rotated(_dice.randf_range(-0.6, 0.6))
	if absf((c.at + way * far).x) > half.x or absf((c.at + way * far).y) > half.y:
		way = (c.home - c.at).normalized().rotated(_dice.randf_range(-0.5, 0.5)) if c.at.distance_to(c.home) > 3.0 else way.rotated(PI * 0.5)
	c.goal = (c.at + way * far).clamp(-half + Vector2.ONE, half - Vector2.ONE)
	_tell("alarm", {"who": c.id, "at": c.at})


func _stroll(c: Creature, around: float) -> void:
	if c.left <= 0.0:
		c.left = _dice.randf_range(2.0, 4.5)
		c.goal = keep_in(c.home + Vector2.from_angle(_dice.randf() * TAU) * _dice.randf() * around, 0.7, false)


func _wisp(c: Creature) -> void:
	c.turn += STEP * 0.6
	c.pace = 1.6
	c.goal = c.home + Vector2(cos(c.turn), sin(c.turn * 1.7)) * 2.5
	if c.lit:  # shy: drifts away from the light
		c.pace = 3.4
		c.goal = (c.at + (c.at - at).normalized() * 3.0).clamp(-half, half)
		c.home = c.at


## Plays tag: runs from who comes, follows who leaves, is curious about who stands.
func _iskrak(c: Creature) -> void:
	var to := at - c.at
	var far := to.length()
	var coming := -to.normalized().dot((at - before) / STEP)
	c.dazzled = c.dazzled + STEP if c.lit else maxf(0.0, c.dazzled - STEP)
	c.running = false
	if c.dazzled > 2.2:
		c.dazzled = 0.0
		c.alert = 1.0
		c.goal = keep_in(c.at - to.normalized().rotated(_dice.randf_range(-0.9, 0.9)) * 6.0, 0.7, false)
		c.left = 1.2
		c.pace = 8.0
		_tell("giggle", {"at": c.at})
	elif c.left > 0.0 and c.at.distance_to(c.goal) > 0.5 and c.alert > 0.0:
		c.pace = 8.0
		c.running = true
	elif coming > 1.0 and far < 9.0:
		c.goal = c.at - to.normalized() * 3.0
		c.pace = 7.5
		c.running = true
		c.alert = 0.0
	elif coming < -1.0 and far < 18.0:
		c.goal = at - to.normalized() * 3.0
		c.pace = 7.0 if far > 3.5 else 0.0
	elif far < 18.0:  # curious: comes closer by himself, slowly
		c.goal = at - to.normalized() * 5.5 if far > 6.0 else c.at
		c.pace = 1.8
	else:
		_stroll(c, 4.0)


## Sharp ears and a hungry belly.
func _szkwalia(c: Creature) -> void:
	var far := c.at.distance_to(at)
	if c.mood == Mood.EAT:
		c.pace = 0.0
		if _wary(c, _hears(c, 0.8) * 2.5 + (1.5 if far < 1.6 else 0.0)):
			_run_away(c)
		elif c.left <= 0.0:
			c.mood = Mood.CALM
		return
	if _wary(c, _hears(c, 1.5) * 4.0 + (0.6 if c.lit else 0.0) + (2.0 if far < 4.0 else 0.0)):
		_run_away(c)
		return
	for bait: Bait in baits:
		if bait.at.distance_to(c.at) < 15.0:
			c.goal = bait.at
			c.pace = 3.6
			if bait.at.distance_to(c.at) < 0.9:
				c.mood = Mood.EAT
				c.left = 7.0
				c.goal = c.at
				bait.left = 0.0
				_tell("eats", {"who": c.id, "at": c.at})
			return
	_stroll(c, 4.0)


## Sleeps until somebody is loud; then a stone, and a stomp for who stands too close.
func _glazomir(c: Creature) -> void:
	c.pace = 0.0
	if c.mood == Mood.AWAKE:
		if _hears(c, 1.2) > 0.0:
			c.left = maxf(c.left, 3.0)
		if c.left <= 0.0:
			c.mood = Mood.CALM
			c.alert = 0.0
		elif at.distance_to(c.at) < 4.2 and c.dazzled <= 0.0 and c.left < 5.0:
			c.dazzled = 2.0
			push = (at - c.at).normalized() * 22.0
			_tell("stomp", {"at": c.at})
		c.dazzled = maxf(0.0, c.dazzled - STEP)
	elif _wary(c, _hears(c, 1.2) * 5.0 + (0.12 if c.lit else 0.0)):
		c.mood = Mood.AWAKE
		c.left = 5.6
		c.dazzled = 0.0
		c.progress *= 0.6
		_tell("alarm", {"who": c.id, "at": c.at})


## Shuts the shell after too much light or when somebody is close; remembers every flash.
func _perlosz(c: Creature) -> void:
	if c.mood == Mood.HIDE:
		c.pace = 0.0
		if c.left <= 0.0:
			c.mood = Mood.CALM
			c.dazzled = 0.0
		return
	c.dazzled = c.dazzled + STEP if c.lit else maxf(0.0, c.dazzled - 1.6 * STEP)
	c.alert = clampf(c.dazzled / 1.5, 0.0, 1.0)
	if c.alert >= 1.0 or at.distance_to(c.at) < 3.2 or _hears(c, 1.0) > 0.25:
		c.mood = Mood.HIDE
		c.left = 3.0
		c.goal = c.at
		_tell("alarm", {"who": c.id, "at": c.at})
	elif c.lit:
		c.goal = c.at
	else:
		_stroll(c, 3.0)


## Circles a burning lantern, never quite evenly; bumps scare her.
func _switka(c: Creature) -> void:
	var far := c.at.distance_to(at)
	if far < 1.5:
		_run_away(c, 8.0)
	elif light_on and far < 17.0:
		if c.left <= 0.0:
			c.left = _dice.randf_range(0.5, 1.4)
			c.willing = not c.willing if _dice.randf() < 0.6 else c.willing
		c.turn = (c.at - at).angle() + (0.5 if c.willing else -0.5)
		c.goal = at + Vector2.from_angle(c.turn) * (4.6 + sin(time * 2.3) * 1.2)
		c.pace = 6.2
	else:
		c.pace = 1.8
		_stroll(c, 4.0)


## Waits for a worthy one.
func _guardian(c: Creature) -> void:
	c.pace = 0.0
	var far := c.at.distance_to(at)
	if not c.willing and far < 4.0 and not c.asked:
		c.asked = true
		_tell("challenge", {"who": c.id})
	elif far > 6.5:
		c.asked = false


## A thief: comes closer while it is dark and freezes in the light. Close enough he is caught red-handed.
func _velmo(c: Creature) -> void:
	var to := at - c.at
	var far := to.length()
	c.running = c.dazzled <= 0.0
	c.pace = 0.0
	c.rest = maxf(0.0, c.rest - STEP)
	if c.dazzled > 0.0:
		c.dazzled -= STEP
		c.alert = 0.0
		if c.dazzled <= 0.0:
			_slip_away(c)
		return
	c.alert = clampf(1.0 - (far - 1.6) / 12.0, 0.0, 1.0) if far < 13.6 else 0.0
	if c.lit:
		if far < RED_HANDED:
			c.dazzled = CAUGHT
			c.running = false
			_tell("red_handed", {"at": c.at})
		else:
			_slip_away(c)
	elif light_on and far < 12.0:
		c.goal = c.at  # dares not move
	elif c.rest > 0.0:
		c.goal = c.at
	elif far < 1.7:
		var what := "bait" if baits_left > 0 else "light"
		if baits_left > 0:
			baits_left -= 1
		else:
			energy = maxf(0.0, energy - ENERGY * 0.4)
		_tell("robbed", {"at": c.at, "what_of": what})
		_slip_away(c)
		c.rest = 12.0
	else:
		c.goal = at - beam * 0.6
		c.pace = 5.4 if far > 9.0 else 3.6


## Without losing what was already caught of him.
func _slip_away(c: Creature) -> void:
	var had := c.progress
	_run_away(c, 12.0)
	c.progress = had
	c.dazzled = 0.0
	c.rest = 4.0


## Runs around the whole valley until somebody has all his parcels; then he comes for them.
func _fulmi(c: Creature) -> void:
	c.running = carried < PARCELS
	if c.running:
		c.pace = 8.0
		if c.at.distance_to(c.goal) < 1.0 or c.left <= 0.0:
			c.left = 6.0
			c.turn += _dice.randf_range(0.9, 1.9)
			c.goal = keep_in(Vector2(cos(c.turn) * half.x, sin(c.turn) * half.y) * 0.72, 0.7, false)
		return
	var far := c.at.distance_to(at)
	c.goal = at + (c.at - at).normalized() * 4.0 if far > 5.0 else c.at
	c.pace = 9.0


## Hates light and company: stamps, then charges straight at where the keeper was. Into a tree or a rock his head spins.
func _rootusk(c: Creature) -> void:
	var far := c.at.distance_to(at)
	c.running = c.dazzled <= 0.0
	c.pace = 0.0
	if c.dazzled > 0.0:
		c.dazzled -= STEP
		c.goal = c.at
		if c.dazzled <= 0.0:
			c.rest = 1.0
		return
	if c.charge != Vector2.ZERO:
		var next := c.at + c.charge * CHARGE * STEP
		if at.distance_to(next) < 1.5:
			push = c.charge.rotated(0.6 if c.charge.cross(at - c.at) > 0.0 else -0.6) * 21.0
			energy = maxf(0.0, energy - ENERGY * 0.25)
			c.charge = Vector2.ZERO
			c.rest = 2.5
			_tell("rammed", {"at": at})
		elif keep_in(next, 0.6, false).distance_to(next) > 0.01:
			var wall := absf(next.x) > half.x or absf(next.y) > half.y
			c.charge = Vector2.ZERO
			c.dazzled = DIZZY * (0.5 if wall else 1.0)
			_tell("crash", {"at": next})
		elif c.at.distance_to(c.home) > CHARGE_FAR:
			c.charge = Vector2.ZERO
			c.rest = 1.5
		else:
			c.pace = CHARGE
			c.goal = c.at + c.charge
			return
		c.goal = c.at
		return
	if c.aiming > 0.0:
		c.aiming -= STEP
		if c.aiming > WARNING * 0.45:  # then he has made up his mind: time to step aside
			c.goal_way = (at - c.at).normalized()
		c.goal = c.at
		if c.aiming <= 0.0:
			c.alert = 0.0
			c.charge = c.goal_way
			c.home = c.at  # from here the charge is measured
		return
	c.rest = maxf(0.0, c.rest - STEP)
	if c.rest <= 0.0 and _wary(c, (1.0 / TEMPER if c.lit else 0.0) + (1.2 if far < 3.2 else 0.0)):
		c.aiming = WARNING
		c.goal = c.at
		_tell("snort", {"at": c.at})
		return
	c.pace = 2.2
	if c.rest <= 0.0 and c.left <= 0.0 and c.at.distance_to(homes[&"rootusk"]) > 5.0:
		c.home = homes[&"rootusk"]  # back to his mud
	_stroll(c, 3.5)
	if c.lit:
		c.goal = c.at


## Walks slowly with her umbrella. The shadow goes around her as it likes; both have to be in the light.
func _umbrelle(c: Creature) -> void:
	var far := c.at.distance_to(at)
	c.shade_before = c.shade
	c.rest = maxf(0.0, c.rest - STEP)
	var both := c.lit and shines_on(c.shade)
	c.dazzled = c.dazzled + STEP if both else maxf(0.0, c.dazzled - 0.4 * STEP)
	if c.dazzled > SHADE_PATIENCE:  # offended: goes to another side
		c.dazzled = 0.0
		c.willing = not c.willing
		c.rest = _dice.randf_range(0.5, 0.9)
		_tell("huff", {"at": c.shade})
	c.turn += STEP * (1.0 if c.willing else -1.0) * (2.6 if c.rest > 0.0 else 0.16)
	var spot := (c.at + Vector2.from_angle(c.turn) * SHADE_FAR).clamp(-half, half)
	c.shade = c.shade.move_toward(spot, 9.0 * STEP)
	c.pace = 1.5
	if far < 2.0:
		c.goal = keep_in(c.at + (c.at - at).normalized() * 2.0, 0.7, false)
		c.pace = 3.0
	elif c.lit:
		c.goal = c.at
	else:
		_stroll(c, 4.0)


## Basalda: the heat is right.
static func cooks(c: Creature) -> bool:
	return c.heat > GOOD.x and c.heat < GOOD.y


## Stands over the cauldron. Light is heat; enough of it cooks, too much boils over.
func _basalda(c: Creature) -> void:
	c.pace = 0.0
	c.goal = c.at
	c.rest = maxf(0.0, c.rest - STEP)
	var wanted := HEATS if c.lit and c.rest <= 0.0 else -COOLS
	c.warming = move_toward(c.warming, wanted, (HEATS + COOLS) / INERTIA * STEP)
	c.heat = clampf(c.heat + c.warming * STEP, 0.0, 1.0)
	if c.heat >= 1.0:
		c.heat = 0.15
		c.warming = 0.0
		c.rest = 1.2
		c.progress *= 0.35
		if at.distance_to(c.at) < SPLASH:
			push = (at - c.at).normalized() * 20.0
		_tell("boiled_over", {"at": c.at})


## Goes round the pond without hurry; where he steps the water freezes at once.
func _rimvald(c: Creature) -> void:
	c.turn += STEP * 0.42
	c.goal = Vector2(pond.x, pond.y) + Vector2.from_angle(c.turn) * 2.0
	c.pace = 1.3 if c.at.distance_to(c.goal) < 1.5 else 3.0
	var under := floe_at(c.at)
	if under:
		under.strong = 1.0
		under.broken = 0.0


func duel_result(won: bool, who: StringName = &"zgliszcz") -> void:
	for c: Creature in creatures:
		if c.card == who and c.here():
			c.willing = won
			if not won:
				c.mood = Mood.GONE


func _free_spot(from_start: float) -> Vector2:
	for i: int in 60:
		var spot := Vector2(_dice.randf_range(-1, 1), _dice.randf_range(-1, 1)) * (half - Vector2(4, 4))
		var ok := spot.distance_to(start) > from_start
		for c: Creature in creatures:
			ok = ok and spot.distance_to(c.home) > 7.0
		if ok:
			return spot
	return Vector2(10, 9)


func _tell(what: String, data: Dictionary) -> void:
	data["what"] = what
	events.append(data)
