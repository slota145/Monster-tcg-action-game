class_name Impact
extends RefCounted
## How hard a blow feels: how long the fight stands still, how much the picture and the phone shake.
## Only feeling: the rules of the fight (BattleSim) know nothing about it.

enum Weight { LIGHT, MIDDLE, HEAVY, HUGE }

## Hurt from which a blow is middle, heavy, huge.
const FROM: Array[float] = [78.0, 160.0, 320.0]
## Seconds the fight stands still. Basic attacks do not stop it: they are too many (measured: 4-5% of a fight is enough).
const STOP: Array[float] = [0.0, 0.05, 0.085, 0.16]
## The last blow: everything stands, then goes slowly for a while (real seconds).
const LAST_STOP := 0.26
const SLOW := 0.8
const SLOW_PACE := 0.3
## Many quick hits must not turn the fight into a slide show: stops are paid from this, and it fills up slowly.
const MOST := 0.17
const REFILL := 0.1
## Milliseconds of vibration, when I am hit and when I hit.
const BUZZ_ME: Array[int] = [0, 30, 60, 120]
const BUZZ_THEM: Array[int] = [0, 0, 18, 45]

## Seconds to stand still, and then to go slowly.
var stop := 0.0
var slow := 0.0
var _purse := MOST


static func weight(amount: float) -> Weight:
	var w := Weight.LIGHT
	for i: int in FROM.size():
		if amount >= FROM[i]:
			w = (i + 1) as Weight
	return w


func hit(w: Weight, blocked := false) -> void:
	var time := minf(STOP[w] * (0.6 if blocked else 1.0), _purse)
	if time < 0.012:  # less than a frame
		return
	_purse -= maxf(0.0, time - stop)
	stop = maxf(stop, time)


func last_blow() -> void:
	stop = LAST_STOP
	slow = SLOW


## Still standing or slow.
func busy() -> bool:
	return stop > 0.0 or slow > 0.0


## Real time goes by. Returns how fast the fight goes now: 0 = stands still, 1 = as always.
func pace(delta: float) -> float:
	_purse = minf(MOST, _purse + delta * REFILL)
	if stop > 0.0:
		stop = maxf(0.0, stop - delta)
		return 0.0
	if slow > 0.0:
		slow = maxf(0.0, slow - delta)
		return SLOW_PACE
	return 1.0
