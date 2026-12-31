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
	STORM,  ## a circle that goes with the hero and hurts again and again for `lasts`
}

var title := ""
var about := ""
var element := Elements.Kind.NONE
var kind := Kind.SHOT
var damage := 0.0
var cooldown := 1.0
var windup := 0.1
var reach := 6.0
var radius := 0.35
var speed := 16.0
var count := 1
## Degrees: of the fan or the cone.
var spread := 0.0
var delay := 0.0
var lasts := 0.0
## Push away (negative: pull in), in meters per second.
var knock := 0.0
var stun := 0.0
var slow := 0.0
## Damage per second for 3 seconds.
var burn := 0.0
## Shield: how much faster the hero walks behind it.
var haste := 1.0
var ultimate := false


static func make(values: Dictionary) -> Skill:
	var skill := Skill.new()
	for key: String in values:
		assert(key in skill, "Skill has no " + key)
		skill.set(key, values[key])
	return skill


## Does it land on a chosen spot (and not just fly in a direction)?
func is_placed() -> bool:
	return kind == Kind.BLAST


## Does it work without aiming?
func is_around() -> bool:
	return kind in [Kind.NOVA, Kind.SHIELD, Kind.STORM]
