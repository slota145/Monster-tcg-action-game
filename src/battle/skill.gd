class_name Skill
extends RefCounted
## One thing a hero can do: an attack, a skill card or an ultimate. Distances in meters, times in seconds.

enum Kind {
	SHOT,   ## flies straight; count > 1 = a fan
	SLASH,  ## a cone in front
	RUSH,   ## runs through, hurting on the way
	BLAST,  ## a marked circle that goes off after `delay`
	LINE,   ## `count` blasts one after another, straight ahead
	NOVA,   ## a circle around the hero
	SHIELD, ## takes `damage` points of hurt for `lasts`
	RAIN,   ## `count` blasts scattered `spread` meters around the chosen spot
	STORM,  ## a circle that goes with the hero and hurts again and again for `lasts`
	BEAM,   ## a ray that gets there at once and bounces off rocks and walls `count` times
	BLINK,  ## the hero disappears and comes out somewhere else
}

## What makes a card different from all others. One for each card; `extra` is the damage of this second part.
enum Trick {
	NONE,
	STICK,     ## shots stay in the ground where you aimed and go off after `delay`
	GROW,      ## a shot gets bigger and stronger on its way
	SHELL,     ## a shield that flies apart when it ends
	SHATTER,   ## nearby rocks break into shards that fly at the enemy
	DEFLECT,   ## shots of the enemy turn back
	AGAIN,     ## after a hit it can be used once more at once
	TWISTER,   ## a slow shot that pulls in and hurts everything around it
	RETURN,    ## shots come back and can hurt again
	FINALE,    ## a storm that ends with a blow
	HOOK,      ## pulls the enemy to you, or you to a rock
	ANSWER,    ## the shield shoots back at whoever hits it
	CARRY,     ## takes the enemy along; into a rock or wall it stuns
	SWARM,     ## shots wait around the hero and fly one by one; three hits = a flash
	CHASE,     ## every next star falls where the enemy is now
	THIEF,     ## takes the speed of the enemy
	LIFE_BALL, ## what was taken flies back to the hero as health
	TRAP,      ## waits in the ground until somebody steps in
	BEHIND,    ## comes out behind the back of the enemy
	SUCTION,   ## pulls in during the whole warning
	REPEAT,    ## happens once more a moment later
	LUCKY,     ## one of three random gifts
	WAVES,     ## three rings, each farther away
	RING,      ## a burning ring that hurts at each crossing
	# unique cards of one hero
	WATCH,     ## stronger with every second stolen before
	EXPRESS,   ## a bolt that jumps through the parcels to the enemy, also from behind a rock
	BILL,      ## one more bolt for each parcel
	CLOUD,     ## steam that hides its hero
	FISTS,     ## falls slower, but each one is big
	CROWN,     ## a fire stays there and shoots sparks by itself
	PAL,       ## a small boulder walks with the hero and jumps at the enemy
	WOLVES,    ## beasts that run after the enemy, over rocks; the hero runs faster with them
	PINCH,     ## holds the enemy; what it caught heals the hero
	ANTLERS,   ## the line gets longer with every wound of its hero
	FOREST,    ## trees shut a circle around the enemy and close in; only a dodge leads out
	LURE,      ## a lantern that draws the enemy for a while, then flashes
	FURROW,    ## a charge; roots come out of its way a moment later and hold whoever stands there
	SWAP,      ## the hero and the shadow change places (Passives.SHADE)
	LADLE,     ## lava; rocks it touches melt and splash too
	THIN_ICE,  ## a road of ice: enemies slide on it, its hero skates
	ZERO,      ## frost stops shots in the air and slows; the cut at the end breaks it all
	GEM,       ## a big crystal stays there; a shot through it splits into five (Passives.SPLIT)
	MASTERPIECE, ## a giant crystal sends rays through all the others, then they all break
	DARE,      ## waits for a blow with open arms, takes it weaker and answers with a fist, the harder the blow
	QUICKSAND, ## dives into the ground and comes out at the chosen spot; a funnel stays there and draws in
	DANCE,     ## a chain ties the enemy to the hero; only a dodge breaks it, and its end hurts
	HALVES,    ## one half of the circle goes off, then the other, then the first again
	NOTE,      ## a note held as long as the button: the longer, the wider and stronger the ring; a strong hit breaks it
	STROKE,    ## paints the ground in the colour of the hero (Passives.COLOURS): one heals, one slows, one hurts
	VERNISSAGE, ## three bands of aurora fall one by one, each with its colour, then all burst at once
	CLAWS,     ## vanishes and strikes from behind; weaker when the enemy has turned around in time
	NIGHT,     ## the enemy sees only what is near; three leaps out of the dark, each after a flash of the eyes
	DOUBLE,    ## a copy of the hero in a mirror stays there and attacks; whoever breaks it gets the shards
	BATS,      ## a swarm flies out in two arcs that close at the chosen spot; each one that bites brings health back
	MOON,      ## for a while every hit gives a drop (Passives.RUBIES), and all of them fly to the hero
	CATCH,     ## jumps up, out of reach; Brumbo charges alone, turns back and catches the hero
	ENCORE,    ## three mirrors around the enemy play the last stolen role at once (Passives.ROLE), or only shine
}

## The card it comes from; empty for a basic attack.
var card: StringName
var title := "":
	get: return Lang.t(title)
var about := "":
	get: return Lang.t(about)
var element := Elements.Kind.NONE
## The second one of a card with two elements: the one that hurts more counts.
var also := Elements.Kind.NONE
var kind := Kind.SHOT
var damage := 0.0
var cooldown := 1.0
var windup := 0.1
var reach := 6.0
var radius := 0.35
var speed := 16.0
var count := 1
## RAIN: time between one and the next.
var gap := 0.2
## Degrees: of the fan or the cone.
var spread := 0.0
var delay := 0.0
var lasts := 0.0
## Push away (negative: pull in), in meters per second.
var knock := 0.0
var stun := 0.0
var slow := 0.0
## Cannot walk for so long, only attack and dodge; blasts only.
var root := 0.0
## Draws enemies in the whole time, in meters per second.
var pull := 0.0
## Shield: how much faster the hero walks behind it.
var haste := 1.0
## Health given to the hero at once.
var heal := 0.0
## Part of the damage that comes back as health.
var drain := 0.0
var ultimate := false
var trick := Trick.NONE
var extra := 0.0
## What stays on the ground: for how long, how wide, damage and health per second, does it slow down.
var pool := 0.0
var pool_radius := 0.0
var pool_damage := 0.0
var pool_heal := 0.0
var pool_slow := false
## The ground is free in the middle: only a ring.
var pool_hole := 0.0
## LINE: across the way instead of ahead; rocks that stay behind, for how long and how wide.
var across := false
var rocks_for := 0.0
var rock_radius := 0.7
## Passives.COLOURS: which colour this copy of the skill has, or -1.
var tint := -1
## Played by the mirrors of an ultimate: does not pay for the next one.
var encore := false

## Values that grow with the level of a hero.
const POWER: Array[StringName] = [&"damage", &"heal", &"extra", &"pool_damage", &"pool_heal"]


static func make(values: Dictionary) -> Skill:
	var skill := Skill.new()
	for key: String in values:
		assert(key in skill, "Skill has no " + key)
		skill.set(key, values[key])
	return skill


func copy() -> Skill:
	var out := Skill.new()
	for property: Dictionary in get_property_list():
		if property["usage"] & PROPERTY_USAGE_SCRIPT_VARIABLE:
			out.set(property["name"], get(property["name"]))
	return out


func elements() -> Array[Elements.Kind]:
	return [element, also] if also else [element]


func multiplier(target: Array[Elements.Kind]) -> float:
	var out := Elements.multiplier(element, target)
	return maxf(out, Elements.multiplier(also, target)) if also else out


## Does it land on a chosen spot (and not just fly in a direction)?
func is_placed() -> bool:
	return (kind in [Kind.BLAST, Kind.RAIN, Kind.BLINK] and trick != Trick.SWAP) or trick in [Trick.STICK, Trick.BATS] or across


## Does it work without aiming?
func is_around() -> bool:
	return kind in [Kind.NOVA, Kind.SHIELD, Kind.STORM] or trick == Trick.SWAP
