"""Makes the game's own sounds from scratch (numpy): assets/audio/tap.wav and market_night.ogg.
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
with tempfile.TemporaryDirectory() as tmp:
    save(tmp + "/m.wav", mix)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp + "/m.wav", "-c:a", "libvorbis", "-q:a", "3", os.path.join(OUT, "market_night.ogg")], check=True)
print("seconds", N / R)
