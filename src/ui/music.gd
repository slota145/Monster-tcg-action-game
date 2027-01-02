class_name Music
extends RefCounted
## Music; plays as long as the given node lives and starts where it stopped before.

const MARKET := preload("res://assets/audio/market_night.ogg")
const VALLEY := preload("res://assets/audio/valley_night.ogg")
const CYNDRA := preload("res://assets/audio/cyndra_night.ogg")
const NERETH := preload("res://assets/audio/nereth_night.ogg")
const BATTLE := preload("res://assets/audio/battle.ogg")

static var _at: Dictionary[AudioStream, float] = {}


static func play(where: Node, stream: AudioStreamOggVorbis = MARKET) -> void:
	var player := AudioStreamPlayer.new()
	stream.loop = true
	player.stream = stream
	player.bus = Settings.MUSIC
	where.add_child(player)
	player.play(_at.get(stream, 0.0))
	where.tree_exiting.connect(func() -> void: _at[stream] = player.get_playback_position())
