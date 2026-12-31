class_name Music
extends RefCounted
## Music of the market; plays as long as the given node lives and starts where it stopped before.

const THEME := preload("res://assets/audio/market_night.ogg")

static var _at := 0.0


static func play(where: Node) -> void:
	var player := AudioStreamPlayer.new()
	var stream: AudioStreamOggVorbis = THEME
	stream.loop = true
	player.stream = stream
	player.bus = Settings.MUSIC
	where.add_child(player)
	player.play(_at)
	where.tree_exiting.connect(func() -> void: _at = player.get_playback_position())
