class_name Expedition
extends RefCounted
## One trip to the land: who can be met, what was caught, and the way to a duel and back.

const HEROES := 4
const WISPS := 2
## In a kingdom there is more room.
const KINGDOM_WISPS := 3
## Who can be met in the kingdoms: those who live there, and those of whom one or two come.
const RESIDENTS: Dictionary[StringName, Array] = {Lands.CYNDRA: [&"iskrak", &"zgliszcz"], Lands.NERETH: [&"perlosz", &"rootusk"]}
const GUESTS: Dictionary[StringName, Array] = {Lands.CYNDRA: [&"basalda", &"tarkana", &"fulmi"], Lands.NERETH: [&"tidara", &"benthra", &"rimvald"]}

## The trip going on, or null.
static var current: Expedition

var sim: LandSim
## What was caught: Collection.scan() results and {"id", "news"} of wisps.
var caught: Array[Dictionary] = []
## Sparks earned with the lantern.
var earned := 0
## The words at the start were already said.
var begun := false
## Who passes through this time, or &"" (strangers.gd).
var stranger: StringName = &""
## The fight with Kettlo that is going on, or null.
var boss: Strangers.Boss


func _init(game: Dictionary, random_seed := 0) -> void:
	var dice := RandomNumberGenerator.new()
	dice.seed = random_seed if random_seed else randi()
	stranger = Strangers.who(game)
	if Lands.here(game) != Lands.VALLEY:
		_to_kingdom(game, dice, Lands.here(game))
		return
	var heroes := _heroes(game, dice, &"perlosz" if stranger == &"rimvald" else &"")  # his pond is frozen
	if stranger:
		heroes.append(stranger)
	sim = LandSim.new(heroes, _wisps(game, dice), dice.randi())
	if Strangers.has_track(game):
		sim.leave_track()


func _to_kingdom(game: Dictionary, dice: RandomNumberGenerator, land: StringName) -> void:
	var heroes: Array[StringName] = []
	heroes.assign(RESIDENTS[land])
	stranger = &"kettlo" if stranger == &"kettlo" else &""
	if stranger:
		heroes.append(stranger)
	else:  # the same ones until a trip ends with something caught, like the strangers of the valley
		var luck := RandomNumberGenerator.new()
		luck.seed = int(game["strangers"]["luck"])
		var ids := GUESTS[land].duplicate()
		for i: int in (2 if luck.randf() < 0.5 else 1):
			var weights := PackedFloat32Array()
			for id: StringName in ids:
				weights.append(6.0 if not Collection.owns(game, id) else 1.0 if not Strangers.finished(game, id) else 0.3)
			heroes.append(ids.pop_at(luck.rand_weighted(weights)))
	sim = kingdom(land, heroes, _wisps(game, dice, KINGDOM_WISPS, Lands.get_land(land).element), dice.randi(), Lands.secrets(game, land))
	if Strangers.has_track(game):
		sim.leave_track()


static func kingdom(land: StringName, heroes: Array[StringName], wisps: Array[StringName], random_seed: int, found: Array) -> KingdomSim:
	match land:
		Lands.NERETH: return NerethSim.new(heroes, wisps, random_seed, found)
	return CyndraSim.new(heroes, wisps, random_seed, found)


## Two new heroes at most, then those worth another scan, then anybody.
static func _heroes(game: Dictionary, dice: RandomNumberGenerator, without: StringName) -> Array[StringName]:
	var groups: Array[Array] = [[], [], []]
	for id: StringName in Heroes.WILD:
		if id == without:
			continue
		groups[0 if not Collection.owns(game, id) else (1 if Collection.level(game, id) < Collection.TOP_LEVEL else 2)].append(id)
	var out: Array[StringName] = []
	for i: int in 3:
		for take: int in (2 if i == 0 else 6):
			if not groups[i].is_empty() and out.size() < HEROES:
				out.append(groups[i].pop_at(dice.randi() % groups[i].size()))
	for id: StringName in groups[0]:
		if out.size() < HEROES:
			out.append(id)
	return out


## Skills not owned yet; first those that somebody in the collection can use.
## In a kingdom two of them are of its element, when there are any.
static func _wisps(game: Dictionary, dice: RandomNumberGenerator, count := WISPS, element := Elements.Kind.NONE) -> Array[StringName]:
	var useful := Collection.missing(game, [Cards.Type.SKILL])
	var out: Array[StringName] = []
	if element != Elements.Kind.NONE:
		var near := useful.filter(func(id: StringName) -> bool: return element in Cards.get_card(id).elements)
		while out.size() < count - 1 and not near.is_empty():
			out.append(near.pop_at(dice.randi() % near.size()))
			useful.erase(out[-1])
	while out.size() < count and not useful.is_empty():
		out.append(useful.pop_at(dice.randi() % useful.size()))
	return out


## Writes a finished scan into the saved game.
func catch_card(game: Dictionary, id: StringName) -> Dictionary:
	var result := Collection.scan(game, id)
	caught.append(result)
	Strangers.caught(game, id)
	earned += Trade.SCAN
	Trade.earn(game, Trade.SCAN)
	if Cards.get_card(id).type == Cards.Type.HERO:
		Errands.note(game, "scan")
		Errands.note(game, "hero", String(id))
	else:
		Errands.note(game, "wisp")
	return result


## Everybody who could be met is caught or gone.
func empty() -> bool:
	return sim.creatures.all(func(c: LandSim.Creature) -> bool: return not c.here())
