class_name DuelMatch
extends RefCounted
## A match: three heroes on each side, every one fights at most once, two victories win.
## Both sides know the teams and the arena, and choose at the same moment.

const WINS := 2


## The match being played, or null.
static var current: DuelMatch

var level := BattleAi.Level.NORMAL
var rival: Rivals.Rival
## 0-3 = a stage against this rival; -1 = a match with somebody met in the arena.
var stage := -1
var mine: Array[Heroes.Hero] = []
var theirs: Array[Heroes.Hero] = []
var arenas: Array[StringName] = []
var round_number := 0
## Won rounds: me, rival.
var score: Array[int] = [0, 0]
var used_mine: Array[int] = []
var used_theirs: Array[int] = []
## The reward was taken or there is none.
var settled := false
var _dice := RandomNumberGenerator.new()


## Against somebody by chance; with `who` against them, in one of their stages (`rival_level` does not matter then).
func _init(game: Dictionary, rival_level: BattleAi.Level, random_seed := 0, who: Rivals.Rival = null, their_stage := 0) -> void:
	_dice.seed = random_seed if random_seed else randi()
	level = rival_level
	for id: StringName in Collection.team(game):
		mine.append(Collection.hero(game, id))
	var strong := 1
	rival = who
	if who:
		stage = their_stage
		level = Rivals.ai_level(who.id, stage)
		strong = Rivals.hero_level(who.id, stage)
	else:
		var open := Rivals.open_ones(game)
		rival = open[_dice.randi() % open.size()]
	for id: StringName in rival.team:
		theirs.append(_random_set(id, strong))
	var places := Arenas.IDS.duplicate()
	for i: int in 3:
		arenas.append(places.pop_at(_dice.randi() % places.size()))


func arena() -> StringName:
	return arenas[round_number]


## The rival chooses without knowing what the player took: by the arena, the team against them and luck.
func choose_theirs() -> int:
	var place := Arenas.get_arena(arena())
	var best := -1
	var best_worth := -1.0
	for i: int in 3:
		if i in used_theirs:
			continue
		var worth := _dice.randf() * 1.2
		worth += 0.5 if place.element in theirs[i].elements else 0.0
		for j: int in 3:
			if j not in used_mine:
				worth += (Elements.multiplier(theirs[i].elements[0], mine[j].elements) - 1.0) * level
		if worth > best_worth:
			best_worth = worth
			best = i
	return best


## Writes down a round: 0 = I won, 1 = the rival did, -1 = nobody.
func record(my_hero: int, their_hero: int, winner: int) -> void:
	used_mine.append(my_hero)
	used_theirs.append(their_hero)
	if winner >= 0:
		score[winner] += 1
	round_number += 1


func over() -> bool:
	return score.max() >= WINS or round_number >= 3


## 0 = me, 1 = the rival, -1 = a draw.
func winner() -> int:
	return -1 if score[0] == score[1] else (0 if score[0] > score[1] else 1)


## Would this result give a star?
func new_star(game: Dictionary) -> bool:
	return winner() == 0 and stage >= 0 and stage == Rivals.stars(game, rival.id)


## Sparks for this result.
func pay(game: Dictionary, no_card := false) -> int:
	var sparks: int = [Trade.DRAW, Trade.WIN[level], Trade.LOSS][winner() + 1]
	if winner() == 0:
		sparks += (Trade.NO_CARD if no_card else 0) + (Rivals.STAR_PAY[stage] if new_star(game) else 0)
	return sparks


## Everything a finished match changes in the saved game, once. `no_card` = there was nothing to choose from.
## Returns {"sparks", "star": bool}.
func settle(game: Dictionary, no_card := false) -> Dictionary:
	if settled:
		return {"sparks": 0, "star": false}
	settled = true
	var how := winner()
	var key: String = ["match_draws", "match_wins", "match_losses"][how + 1]
	game[key] = int(game.get(key, 0)) + 1
	var sparks := pay(game, no_card)
	var star := new_star(game)
	if star:
		Rivals.beaten(game, rival.id, stage)
	if how == 0:
		Errands.note(game, "match")
	Errands.note(game, "rival", String(rival.id))
	Trade.earn(game, sparks)
	Trade.restock(game)
	return {"sparks": sparks, "star": star}


## Counts as lost and pays nothing.
func give_up(game: Dictionary) -> void:
	if not settled:
		settled = true
		game["match_losses"] = int(game.get("match_losses", 0)) + 1


## A sensible random set: the hero's own cards with some changed.
func _random_set(id: StringName, strong: int) -> Heroes.Hero:
	var own := Heroes.get_hero(id).own
	var skills := own.slice(0, 3)
	var weapons: Array[StringName] = [&""]
	for card_id: StringName in Cards.all():
		var card := Cards.get_card(card_id)
		if not Cards.fits(card, id):
			continue
		if card.type == Cards.Type.SKILL and card_id not in skills and _dice.randf() < 0.25:
			skills[_dice.randi() % 3] = card_id
		elif card.type == Cards.Type.WEAPON and level != BattleAi.Level.EASY:
			weapons.append(card_id)
	var set_of: Array[StringName] = skills
	set_of.append(own[3])
	return Heroes.with_cards(id, set_of, weapons[_dice.randi() % weapons.size()], strong)
