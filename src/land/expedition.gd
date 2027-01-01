class_name Expedition
extends RefCounted
## One trip to the land: who can be met, what was caught, and the way to a duel and back.

const HEROES := 4
const WISPS := 2

## The trip going on, or null.
static var current: Expedition

var sim: LandSim
## What was caught: Collection.scan() results and {"id", "news"} of wisps.
var caught: Array[Dictionary] = []
## Sparks earned with the lantern.
var earned := 0
## The words at the start were already said.
var begun := false


func _init(game: Dictionary, random_seed := 0) -> void:
	var dice := RandomNumberGenerator.new()
	dice.seed = random_seed if random_seed else randi()
	sim = LandSim.new(_heroes(game, dice), _wisps(game, dice), dice.randi())
	sim.leave_parcels(Guests.lost_now(game))


## Two new heroes at most, then those worth another scan, then anybody.
static func _heroes(game: Dictionary, dice: RandomNumberGenerator) -> Array[StringName]:
	var groups: Array[Array] = [[], [], []]
	for id: StringName in Heroes.WILD:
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
static func _wisps(game: Dictionary, dice: RandomNumberGenerator) -> Array[StringName]:
	var useful := Collection.missing(game, [Cards.Type.SKILL])
	var out: Array[StringName] = []
	while out.size() < WISPS and not useful.is_empty():
		out.append(useful.pop_at(dice.randi() % useful.size()))
	return out


## Writes a finished scan into the saved game.
func catch_card(game: Dictionary, id: StringName) -> Dictionary:
	var result := Collection.scan(game, id)
	caught.append(result)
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
