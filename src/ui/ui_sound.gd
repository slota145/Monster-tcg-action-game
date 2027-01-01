class_name UiSound
extends RefCounted
## Short sounds of the interface and the fight, by name (assets/audio/<name>.wav, tools/make_sounds.py).

const SOUNDS: Dictionary[String, AudioStream] = {
	"tap": preload("res://assets/audio/tap.wav"), "shot": preload("res://assets/audio/shot.wav"),
	"swing": preload("res://assets/audio/swing.wav"), "hit": preload("res://assets/audio/hit.wav"),
	"burst": preload("res://assets/audio/burst.wav"), "boom": preload("res://assets/audio/boom.wav"),
	"shield": preload("res://assets/audio/shield.wav"), "ultimate": preload("res://assets/audio/ultimate.wav"),
	"light": preload("res://assets/audio/light.wav"), "alarm": preload("res://assets/audio/alarm.wav"),
	"throw": preload("res://assets/audio/throw.wav"), "step": preload("res://assets/audio/step.wav"),
	"caught": preload("res://assets/audio/caught.wav"), "coins": preload("res://assets/audio/coins.wav"),
	"fire": preload("res://assets/audio/fire.wav"), "earth": preload("res://assets/audio/earth.wav"),
	"air": preload("res://assets/audio/air.wav"), "water": preload("res://assets/audio/water.wav"),
	"lumen": preload("res://assets/audio/lumen.wav"), "dark": preload("res://assets/audio/dark.wav"),
	"win": preload("res://assets/audio/win.wav"), "lose": preload("res://assets/audio/lose.wav"),
}
const VOICES := 10

static var _players: Array[AudioStreamPlayer] = []
static var _next := 0


static func tap() -> void:
	play("tap")


static func play(sound: String) -> void:
	if _players.is_empty():
		for i: int in VOICES:
			var player := AudioStreamPlayer.new()
			player.bus = Settings.EFFECTS
			Session.add_child(player)  # outlives a change of scene
			_players.append(player)
	var voice := _players[_next]
	_next = (_next + 1) % VOICES
	voice.stream = SOUNDS[sound]
	voice.pitch_scale = 1.0 if sound in ["tap", "win", "lose", "ultimate", "caught", "coins"] else randf_range(0.9, 1.12)
	voice.play()
