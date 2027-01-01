class_name Elements
extends RefCounted
## The six elements: water > fire > air > earth > water; light and darkness hurt each other more.

enum Kind { NONE, FIRE, WATER, EARTH, AIR, LIGHT, DARK }

const STRONG := 1.12
const WEAK := 0.92
const BEATS: Dictionary[Kind, Kind] = {Kind.WATER: Kind.FIRE, Kind.FIRE: Kind.AIR, Kind.AIR: Kind.EARTH, Kind.EARTH: Kind.WATER}
const NAMES: Dictionary[Kind, String] = {Kind.NONE: "Neutralny", Kind.FIRE: "Ogień", Kind.WATER: "Woda", Kind.EARTH: "Ziemia",
	Kind.AIR: "Powietrze", Kind.LIGHT: "Światło", Kind.DARK: "Ciemność"}
const COLORS: Dictionary[Kind, Color] = {Kind.NONE: Color("#d8d4e8"), Kind.FIRE: Color("#ff7a2e"), Kind.WATER: Color("#3fa9ff"),
	Kind.EARTH: Color("#d9a441"), Kind.AIR: Color("#6ff0d0"), Kind.LIGHT: Color("#fff0a0"), Kind.DARK: Color("#a050ff")}


static func title(kind: Kind) -> String:
	return Lang.t(NAMES[kind])


## How much more or less an attack hurts someone of these elements.
static func multiplier(attack: Kind, target: Array[Kind]) -> float:
	var out := 1.0
	for kind: Kind in target:
		if BEATS.get(attack, Kind.NONE) == kind and kind != Kind.NONE:
			out *= STRONG
		elif BEATS.get(kind, Kind.NONE) == attack and attack != Kind.NONE:
			out *= WEAK
		elif (attack == Kind.LIGHT and kind == Kind.DARK) or (attack == Kind.DARK and kind == Kind.LIGHT):
			out *= STRONG
	return out
