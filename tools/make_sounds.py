"""Makes sounds from scratch (numpy): the interface, the land, the results and the music. Blows, spells and voices: take_sounds.py.
Usage: python3 tools/make_sounds.py   (needs ffmpeg)"""
import os, subprocess, tempfile, wave
import numpy as np

R = 44100
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "audio")
rng = np.random.default_rng(11)


def save(path, x):
    x = np.atleast_2d(x)
    with wave.open(path, "wb") as f:
        f.setnchannels(x.shape[0]); f.setsampwidth(2); f.setframerate(R)
        f.writeframes((np.clip(x.T, -1, 1) * 32767).astype("<i2").tobytes())


t = np.arange(int(R * 0.12)) / R
save(os.path.join(OUT, "tap.wav"), 0.35 * (np.sin(2 * np.pi * 620 * t) * np.exp(-t * 55) + 0.5 * np.sin(2 * np.pi * 1240 * t) * np.exp(-t * 90)) * np.minimum(1, t * 900))

def noise(n, soft):  # noise with the high tones taken off
    x = rng.uniform(-1, 1, n); k = np.exp(-np.arange(soft * 6) / soft); return np.convolve(x, k / k.sum(), "same") * np.sqrt(soft)


def sweep(a, b, seconds, fall):  # a tone that slides from a to b Hz
    t = np.arange(int(R * seconds)) / R; f = b + (a - b) * np.exp(-t * fall)
    return np.sin(2 * np.pi * np.cumsum(f) / R)


def effect(name, x, fall, gain, attack=0.003):
    t = np.arange(len(x)) / R
    x = x * np.exp(-t * fall) * np.minimum(1, t / attack) * np.minimum(1, (len(x) / R - t) / 0.02)
    save(os.path.join(OUT, name + ".wav"), x / np.abs(x).max() * gain)


length = lambda s: int(R * s)
effect("shot", sweep(900, 260, 0.2, 18) + 0.5 * noise(length(0.2), 3), 18, 0.32)
effect("swing", noise(length(0.28), 6) * np.sin(np.pi * np.linspace(0, 1, length(0.28))), 4, 0.35, 0.04)
effect("burst", sweep(150, 45, 0.6, 12) + 0.9 * noise(length(0.6), 14), 8, 0.6)
effect("shield", sweep(330, 660, 0.6, 7) + 0.6 * sweep(495, 990, 0.6, 7), 6, 0.35, 0.03)
effect("ultimate", sweep(70, 420, 1.3, 1.8) + 0.5 * sweep(105, 640, 1.3, 1.8) + 0.4 * noise(length(1.3), 8), 1.2, 0.6, 0.5)
for name, tones in (("win", (62, 66, 69, 74)), ("lose", (62, 58, 55, 50))):
    x = np.zeros(length(2.0))
    for i, tone in enumerate(tones):
        t = np.arange(length(2.0) - length(i * 0.17)) / R; f = 440 * 2 ** ((tone - 69) / 12)
        x[length(i * 0.17):] += np.exp(-t * 2.6) * np.minimum(1, t * 200) * (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t))
    effect(name, x, 0.3, 0.5)

# Music: a slow walk (one step of the colossus = 2.6 s), pads, plucked strings and bells. Everything wraps
# around the end, so the loop has no seam.
BEAT = 0.65
BARS = [(38, 50, 57, 62, 65), (34, 50, 58, 62, 65), (41, 53, 57, 60, 65), (36, 52, 55, 60, 67),
        (38, 53, 57, 62, 69), (43, 50, 58, 62, 67), (34, 53, 58, 62, 65), (33, 52, 57, 61, 64)] * 2
N = int(R * BEAT * 8 * len(BARS))
mix = np.zeros((2, N))
hz = lambda n: 440 * 2 ** ((n - 69) / 12)


def put(sound, at, pan=0.0, gain=1.0):
    i = (int(at * R) + np.arange(len(sound))) % N
    mix[0, i] += sound * gain * np.sqrt((1 - pan) / 2)
    mix[1, i] += sound * gain * np.sqrt((1 + pan) / 2)


def pad(n, length):
    t = np.arange(int(R * (length + 2.5))) / R
    env = np.minimum(1, t / 1.8) * np.minimum(1, (length + 2.5 - t) / 2.5)
    f = hz(n)
    return env * sum(np.sin(2 * np.pi * f * h * d * t + p) / h ** 1.8 for h in (1, 2, 3, 4) for d, p in ((0.998, 0), (1.002, 1.3)))


def pluck(n, length=2.2):  # Karplus-Strong string
    size = int(R / hz(n)); line = rng.uniform(-1, 1, size); out = np.empty(int(R * length)); k = 0
    while k < len(out):
        m = min(size, len(out) - k); out[k:k + m] = line[:m]; k += m
        line = 0.4985 * (line + np.roll(line, -1))
    return out * np.minimum(1, np.arange(len(out)) / 80)


def bell(n):
    t = np.arange(int(R * 4)) / R
    return sum(a * np.sin(2 * np.pi * hz(n) * h * t) * np.exp(-t * d) for h, a, d in ((1, 1, 1.4), (2.76, 0.35, 2.6), (5.4, 0.12, 5)))


for b, chord in enumerate(BARS):
    start = b * 8 * BEAT
    for i, n in enumerate(chord):
        put(pad(n, 8 * BEAT), start, (-0.5, 0.4, -0.2, 0.5, 0)[i], 0.040)
    for s in (0, 4):  # the steps, deep and far
        t = np.arange(int(R * 1.1)) / R
        put(np.sin(2 * np.pi * (38 * t + 7 * (1 - np.exp(-t * 14)))) * np.exp(-t * 5), start + s * BEAT, 0, 0.30)
    order = (1, 3, 2, 4, 3, 2, 4, 3) if b % 2 else (1, 2, 3, 4, 2, 3, 4, 2)
    for s, k in enumerate(order):
        if rng.random() < 0.85:
            put(pluck(chord[k] + (12 if k > 2 else 0)), start + s * BEAT + rng.uniform(0, 0.015), 0.35 * (-1) ** s, 0.13)
    if b >= 4 and b % 2 == 0:
        put(bell(chord[4] + 12), start + 2 * BEAT, 0.3, 0.06)
        put(bell(chord[3] + 12), start + 5 * BEAT, -0.3, 0.05)
for d, g in ((0.31, 0.28), (0.47, 0.20), (0.73, 0.13)):  # a simple echo
    mix += g * np.roll(mix[::-1], int(d * R), axis=1)
mix *= 0.6 / np.abs(mix).max()


def write_music(name, mix):
    with tempfile.TemporaryDirectory() as tmp:
        save(tmp + "/m.wav", mix)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp + "/m.wav", "-c:a", "libvorbis", "-q:a", "3", os.path.join(OUT, name)], check=True)


write_music("market_night.ogg", mix)

# Battle: 132 beats a minute, drums and a driving bass under plucked runs.
BEAT = 60 / 132
CHORDS = [(38, 62, 65, 69), (38, 62, 65, 70), (34, 58, 62, 65), (36, 60, 64, 67), (38, 62, 65, 69), (41, 60, 65, 69), (43, 58, 62, 67), (45, 61, 64, 69)] * 3
N = int(R * BEAT * 4 * len(CHORDS)); mix = np.zeros((2, N))
t = np.arange(length(0.3)) / R
KICK = np.sin(2 * np.pi * np.cumsum(45 + 110 * np.exp(-t * 35)) / R) * np.exp(-t * 11)
SNARE = (noise(length(0.18), 2) * 0.6 + np.sin(2 * np.pi * 190 * t[:length(0.18)])) * np.exp(-t[:length(0.18)] * 22)
HAT = np.diff(rng.uniform(-1, 1, length(0.05) + 1)) * np.exp(-t[:length(0.05)] * 90)
for b, c in enumerate(CHORDS):
    s0 = b * 4 * BEAT; full = b >= 8
    for k in (0, 1.5, 2, 3.5) if b % 2 else (0, 1.5, 2.5):
        put(KICK, s0 + k * BEAT, 0, 0.55)
    for k in (1, 3):
        put(SNARE, s0 + k * BEAT, 0.1, 0.24)
    for k in range(8):
        put(HAT, s0 + k * BEAT / 2, -0.3, 0.05 if k % 2 else 0.03)
        t2 = np.arange(length(BEAT * 0.48)) / R; f = hz(c[0] + (12 if k in (3, 6) else 0))
        put(np.tanh(2.2 * sum(np.sin(2 * np.pi * f * h * t2) / h for h in (1, 2, 3, 4))) * np.exp(-t2 * 5) * np.minimum(1, t2 * 300), s0 + k * BEAT / 2, 0, 0.16)
    run = [1, 2, 3, 2, 1, 3, 2, 3, 1, 2, 3, 2, 3, 2, 1, 2] if full else [1, 0, 3, 0, 2, 0, 3, 0] * 2
    for k, i in enumerate(run):
        if i:
            put(pluck(c[i] + (12 if full and k % 4 == 2 else 0), 0.8), s0 + k * BEAT / 4, 0.4 * (-1) ** k, 0.15)
    for i in (1, 2, 3):
        put(pad(c[i], 4 * BEAT)[: length(4 * BEAT + 2.5)], s0, (i - 2) * 0.5, 0.025 if not full else 0.04)
    if b >= 16 and b % 2 == 0:
        put(bell(c[3] + 12), s0, 0.2, 0.09)
mix *= 0.6 / np.abs(mix).max()
write_music("battle.ogg", mix)
print("done")

# The land: last, so everything above stays the same.
rng = np.random.default_rng(5)
effect("light", sweep(300, 520, 0.35, 12) + 0.4 * sweep(600, 1040, 0.35, 12), 7, 0.25, 0.02)
effect("alarm", np.concatenate([sweep(700, 1250, 0.09, 20), sweep(800, 1500, 0.16, 16)]), 5, 0.3)
effect("throw", noise(length(0.3), 4) * np.sin(np.pi * np.linspace(0, 1, length(0.3))), 5, 0.3, 0.05)
effect("step", noise(length(0.12), 10), 30, 0.12)
x = np.zeros(length(2.4))
for i, tone in enumerate((69, 74, 78, 81, 86)):
    t = np.arange(length(2.4) - length(i * 0.09)) / R
    x[length(i * 0.09):] += bell(tone)[: len(t)]
effect("caught", x, 0.6, 0.5)

# Night in the valley: slow pads, few bells, a low flute-like voice and crickets.
BEAT = 0.8
CHORDS = [(45, 57, 60, 64, 71), (41, 57, 60, 65, 72), (48, 55, 64, 67, 74), (43, 55, 59, 62, 69), (45, 57, 60, 64, 76), (38, 57, 60, 65, 74), (41, 53, 57, 64, 72), (40, 56, 59, 64, 71)]
N = int(R * BEAT * 8 * len(CHORDS)); mix = np.zeros((2, N))
for b, c in enumerate(CHORDS):
    s0 = b * 8 * BEAT
    for i, n in enumerate(c[:4]):
        put(pad(n, 8 * BEAT), s0, (-0.5, 0.5, -0.2, 0.3)[i], 0.045)
    for k, i in ((0, 1), (1.5, 3), (3, 2), (5, 4), (6.5, 3)):
        if rng.random() < 0.75:
            put(pluck(c[i] + 12, 2.6), s0 + k * BEAT, 0.4 * (-1) ** i, 0.09)
    put(bell(c[4] + 12), s0 + (2 + b % 3) * BEAT, -0.3, 0.045)
    if b % 2:
        t = np.arange(length(3.0)) / R; f = hz(c[4])
        put(np.sin(2 * np.pi * f * t + 0.9 * np.sin(2 * np.pi * 5 * t)) * np.sin(np.pi * t / 3.0) ** 2, s0 + 4 * BEAT, 0.2, 0.05)
for i in range(int(N / R / 1.7)):
    t = np.arange(length(0.5)) / R; f = rng.uniform(3900, 4700)
    put(np.sin(2 * np.pi * f * t) * (np.sin(2 * np.pi * 21 * t) > 0) * np.sin(np.pi * t / 0.5), i * 1.7 + rng.uniform(0, 0.8), rng.uniform(-0.9, 0.9), rng.uniform(0.004, 0.012))
for d, g in ((0.37, 0.3), (0.61, 0.22), (0.97, 0.15)):
    mix += g * np.roll(mix[::-1], int(d * R), axis=1)
write_music("valley_night.ogg", mix * 0.55 / np.abs(mix).max())

# The market.
x = np.zeros(length(0.9))
for i, tone in enumerate((88, 93, 97, 100)):
    t = np.arange(length(0.9) - length(i * 0.055)) / R
    x[length(i * 0.055):] += (np.sin(2 * np.pi * hz(tone) * t) + 0.5 * np.sin(2 * np.pi * hz(tone) * 2.76 * t)) * np.exp(-t * 14)
effect("coins", x, 1.0, 0.35)

# Cyndra: a forge far away. Heavy drums, hammers that answer each other, a dark mode, big bells and the breath of the lava.
rng = np.random.default_rng(21)
effect("bell", sum(a * np.sin(2 * np.pi * 138 * h * np.arange(length(3.2)) / R) * np.exp(-np.arange(length(3.2)) / R * d) for h, a, d in ((0.5, 0.5, 0.9), (1, 1, 1.1), (1.19, 0.55, 1.5), (2.0, 0.5, 1.9), (2.74, 0.35, 2.8), (4.1, 0.16, 5))), 0.3, 0.6, 0.002)
BEAT = 0.56
CHORDS = [(38, 50, 57, 62, 65), (38, 51, 58, 63, 67), (36, 52, 55, 60, 67), (38, 50, 57, 62, 69), (34, 53, 58, 62, 65), (36, 55, 60, 63, 67), (39, 51, 58, 63, 70), (33, 52, 57, 61, 64)] * 2
N = int(R * BEAT * 8 * len(CHORDS)); mix = np.zeros((2, N))


def drum(f, fall, seconds=0.9):
    t = np.arange(length(seconds)) / R
    return np.sin(2 * np.pi * (f * t + 5 * (1 - np.exp(-t * 22)))) * np.exp(-t * fall) + 0.10 * noise(len(t), 9) * np.exp(-t * 26)


def hammer(f):
    t = np.arange(length(1.1)) / R
    return sum(a * np.sin(2 * np.pi * f * h * t) * np.exp(-t * d) for h, a, d in ((1, 1, 7), (2.32, 0.7, 10), (3.87, 0.4, 16))) + 0.3 * noise(len(t), 1) * np.exp(-t * 90)


for b, c in enumerate(CHORDS):
    s0 = b * 8 * BEAT
    for i, n in enumerate(c[:4]):
        put(pad(n, 8 * BEAT), s0, (-0.5, 0.5, -0.2, 0.3)[i], 0.042)
    for k, g in ((0, 0.34), (3, 0.16), (4, 0.26), (6.5, 0.14)):
        put(drum(44 if k in (0, 4) else 62, 5), s0 + k * BEAT, 0, g)
    if b % 4 != 0:
        for k, f, g in ((2, 1180, 0.030), (2.5, 1180, 0.016), (6, 890, 0.026), (7, 1180, 0.014)):
            put(hammer(f), s0 + k * BEAT, 0.6 if f > 1000 else -0.6, g)
    for k, i in ((0, 1), (1, 2), (1.5, 3), (3, 2), (4, 1), (5, 3), (5.5, 4), (7, 2)):
        if rng.random() < 0.78:
            put(pluck(c[i], 2.0), s0 + k * BEAT, 0.35 * (-1) ** i, 0.12)
    if b % 4 == 3:
        put(bell(c[1]), s0, 0.2, 0.10)
    if b % 2 and b > 3:  # a low voice that carries the tune
        for k, i, long in ((0, 3, 2.0), (3, 4, 1.2), (5, 3, 1.6)):
            t = np.arange(length(long)) / R; f = hz(c[i])
            put(sum(np.sin(2 * np.pi * f * h * t + 0.5 * h * np.sin(2 * np.pi * 4.6 * t)) / h ** 1.6 for h in (1, 2, 3, 5)) * np.sin(np.pi * t / long) ** 1.2, s0 + k * BEAT, -0.15, 0.040)
t = np.arange(N) / R
breath = noise(N, 40) * (0.5 - 0.5 * np.cos(2 * np.pi * np.round(t[-1] / 9) * t / t[-1])) ** 2
mix += 0.018 * breath
for d, g in ((0.28, 0.26), (0.56, 0.20), (0.91, 0.12)):
    mix += g * np.roll(mix[::-1], int(d * R), axis=1)
write_music("cyndra_night.ogg", mix * 0.77 / np.abs(mix).max())

# Nereth: a slow waltz on the waves. A harp, a glass voice, low strings and the sea itself. Also the surf and the great conch.
rng = np.random.default_rng(31)
n = length(2.6); t = np.arange(n) / R
surge = np.sin(np.pi * np.linspace(0, 1, n) ** 0.6) ** 2
effect("surf", (noise(n, 26) * 0.9 + 0.35 * noise(n, 5) * surge) * surge, 0.5, 0.45, 0.25)
n = length(2.8); t = np.arange(n) / R
f = 110 * (1 + 0.06 * (1 - np.exp(-t * 5)) + 0.006 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t))
a = 2 * np.pi * np.cumsum(f) / R
effect("conch", sum(g * np.sin(a * h) for h, g in ((1, 1), (2, 0.75), (3, 0.5), (4, 0.22), (5, 0.12), (6, 0.05))) * (0.3 + 0.7 * np.minimum(1, t * 4)) + 0.10 * noise(n, 6), 0.9, 0.5, 0.12)
BEAT = 0.62
CHORDS = [(38, 50, 57, 62, 66, 73), (35, 50, 57, 62, 66, 71), (43, 50, 59, 62, 66, 74), (40, 52, 59, 62, 67, 71), (38, 50, 57, 62, 66, 69), (42, 49, 57, 61, 66, 73), (43, 50, 59, 62, 67, 76), (33, 49, 57, 62, 64, 71)] * 2
N = int(R * BEAT * 12 * len(CHORDS)); mix = np.zeros((2, N))


def glass(n, seconds):
    t = np.arange(length(seconds)) / R; f = hz(n)
    return sum(g * np.sin(2 * np.pi * f * h * t + 0.35 * np.sin(2 * np.pi * 4.4 * t)) for h, g in ((1, 1), (2, 0.22), (3, 0.10))) * np.sin(np.pi * np.minimum(1, t / seconds)) ** 0.8 * np.minimum(1, t * 6)


TUNE = [((0, 5, 3), (3, 4, 2), (5, 5, 1), (6, 3, 4.5)), ((0, 4, 2), (2, 5, 1), (3, 4, 3), (6, 2, 5)), ((0, 5, 4), (4, 4, 2), (6, 5, 4.5)), ((0, 4, 3), (3, 3, 3), (6, 4, 5))]
for b, c in enumerate(CHORDS):
    s0 = b * 12 * BEAT
    for i, n in enumerate(c[:4]):
        put(pad(n, 12 * BEAT), s0, (-0.5, 0.5, -0.2, 0.3)[i], 0.036)
    for bar in range(4):  # a harp that goes up and comes down like the water
        for k, i in enumerate((0, 2, 4, 5, 3, 2) if bar % 2 == 0 else (1, 3, 5, 4, 3, 2)):
            if rng.random() < 0.86:
                put(pluck(c[i] + (12 if i > 1 else 0), 2.4), s0 + (bar * 3 + k * 0.5) * BEAT, 0.55 * np.sin(k + bar), 0.105 if k == 0 else 0.066)
    if b % 8 > 1:
        for at, i, long in TUNE[b % 4]:
            put(glass(c[i] + (12 if b >= 8 and i < 5 else 0), long * BEAT + 0.6), s0 + at * BEAT, 0.15, 0.052)
    if b % 2:
        put(bell(c[3] + 12), s0 + 9 * BEAT, -0.4, 0.05)
t = np.arange(N) / R
for side in (0, 1):  # waves come from one side and leave on the other
    swell = (0.5 - 0.5 * np.cos(2 * np.pi * np.round(t[-1] / 7.5) * t / t[-1] + side * 0.9)) ** 2
    mix[side] += 0.024 * noise(N, 30) * swell
for d, g in ((0.31, 0.30), (0.62, 0.22), (0.93, 0.15)):
    mix += g * np.roll(mix[::-1], int(d * R), axis=1)
write_music("nereth_night.ogg", mix * 0.6 / np.abs(mix).max())
