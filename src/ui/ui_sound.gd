class_name UiSound
extends RefCounted
## Short sounds of the interface, the land and the fight, by name: assets/audio/<name>.wav
## (blows, spells and voices: tools/take_sounds.py; the rest: tools/make_sounds.py).

const FOLDER := "res://assets/audio/%s.wav"
## Sounds with a few takes (<name>_1, <name>_2...): another one each time.
const TAKES: Dictionary[String, int] = {"hit_none": 2, "hit_fire": 2, "hit_earth": 2, "hit_air": 2, "hit_water": 2, "hit_lumen": 2, "hit_dark": 2, "heavy": 2}
## Always the same pitch.
const TRUE_PITCH: Array[String] = ["tap", "win", "lose", "ultimate", "caught", "coins", "ko"]
const VOICES := 16
## The same sound sooner than this is the same blow; a little later it is quieter, so that a hail of hits is not a roar.
const TOO_SOON := 45
const SOON := 220

static var _players: Array[AudioStreamPlayer] = []
static var _next := 0
static var _sounds: Dictionary[String, AudioStream] = {}
static var _last: Dictionary[String, int] = {}
static var _take := 0


static func tap() -> void:
	play("tap")


## `loud` in dB.
static func play(sound: String, loud := 0.0, pitch := 1.0) -> void:
	if _players.is_empty():
		for i: int in VOICES:
			var player := AudioStreamPlayer.new()
			player.bus = Settings.EFFECTS
			Session.add_child(player)  # outlives a change of scene
			_players.append(player)
	var now := Time.get_ticks_msec()
	var ago: int = now - _last.get(sound, -9999)
	if ago < TOO_SOON:
		return
	_last[sound] = now
	var voice := _players[_next]
	_next = (_next + 1) % VOICES
	voice.stream = _stream(sound)
	voice.volume_db = loud - (5.0 if ago < SOON else 0.0)
	voice.pitch_scale = pitch * (1.0 if sound in TRUE_PITCH else randf_range(0.94, 1.07))
	voice.play()


## Reads the sounds of a fight before it starts, so that the first blow does not stutter.
static func warm_up(sounds: Array[String]) -> void:
	for sound: String in sounds:
		for file: String in files(sound):
			_read(file)


static func files(sound: String) -> Array[String]:
	var list: Array[String] = []
	if not TAKES.has(sound):
		list.append(FOLDER % sound)
	for i: int in TAKES.get(sound, 0):
		list.append(FOLDER % ("%s_%d" % [sound, i + 1]))
	return list


static func _stream(sound: String) -> AudioStream:
	var list := files(sound)
	_take += 1
	return _read(list[_take % list.size()])


static func _read(file: String) -> AudioStream:
	if not _sounds.has(file):
		_sounds[file] = load(file) as AudioStream
	return _sounds[file]
