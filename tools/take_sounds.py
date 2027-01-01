"""Makes the sounds of blows, spells and voices (assets/audio/*.wav) from the recordings in art/dzwieki (PixelLab).
Each sound: a few layers, cut at the moment of the blow, with less mud below (a phone plays nothing under ~300 Hz),
a sharp start, and one loudness measured where a phone can play.
Usage: python3 tools/take_sounds.py   (needs ffmpeg)"""
import os, subprocess, wave
import numpy as np

R = 44100
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FROM, OUT = os.path.join(HERE, "art", "dzwieki"), os.path.join(HERE, "assets", "audio")


def load(name):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(FROM, name + ".flac"), "-f", "s16le", "-ac", "1", "-ar", str(R), "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, "<i2").astype(float) / 32768


def level(x, seconds=0.006):
    k = int(R * seconds)
    return np.sqrt(np.convolve(x * x, np.ones(k) / k, "same"))


def tone(x, curve):  # gain in dB at some frequencies, smooth between them
    f = np.fft.rfftfreq(len(x), 1 / R)
    hz, db = zip(*curve)
    return np.fft.irfft(np.fft.rfft(x) * 10 ** (np.interp(np.log(f + 1), np.log(hz), db) / 20), len(x))


THIN = [(30, -40), (70, -14), (160, -7), (400, 0), (1500, 3), (5000, 4), (12000, 0)]  # most recordings: mud out, crack up
FULL = [(25, -30), (50, -4), (160, -2), (400, 1), (1500, 4), (5000, 4), (12000, 0)]   # hard blows keep their chest
PLAIN = [(30, -40), (120, -6), (300, 0), (7000, 0), (12000, -4)]
CRACK = [(300, -40), (900, -6), (2000, 0), (9000, 0), (14000, -6)]


def layer(name, gain=1.0, curve=THIN, fall=None, drive=1.5, at=0.0, hold=0.03, start=0.25, pitch=1.0):
    """fall = seconds in which it gets 3 times quieter, after `hold`; start = part of full loudness where it is cut."""
    x = load(name)
    if pitch != 1.0:
        x = np.interp(np.arange(0, len(x) - 1, pitch), np.arange(len(x)), x)
    x = tone(x, curve)
    e = level(x)
    x = x[max(0, int(np.argmax(e > e.max() * start)) - int(0.003 * R)):]
    x = np.tanh(x / np.abs(x).max() * drive)  # drive also makes overtones of the bass: that is how a phone plays a deep blow
    t = np.arange(len(x)) / R
    if fall:
        x *= np.exp(-np.maximum(0, t - hold) / fall * 1.1) * (1 + 0.8 * np.exp(-t / 0.012))
    return np.concatenate([np.zeros(int(at * R)), x / np.abs(x).max() * gain])


def phone_loudness(x):  # dB of the loudest 60 ms between 350 Hz and 8 kHz
    y = tone(x, [(200, -60), (350, 0), (8000, 0), (11000, -60)])
    return 20 * np.log10(level(y, 0.06).max())


def make(name, seconds, loud, *layers, attack=0.001):
    x = np.zeros(int(seconds * R))
    for part in layers:
        n = min(len(x), len(part))
        x[:n] += part[:n]
    t = np.arange(len(x)) / R
    x *= np.minimum(1, t / attack) * np.minimum(1, (seconds - t) / min(0.12, seconds / 3))
    for _ in range(4):  # the limiter takes a little away, so it is set again
        x *= 10 ** ((loud - phone_loudness(x)) / 20)
        x = np.where(np.abs(x) > 0.7, np.sign(x) * (0.7 + 0.28 * np.tanh((np.abs(x) - 0.7) / 0.28)), x)
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(R)
        f.writeframes((x * 32767).astype("<i2").tobytes())
    print("%-16s %.2f s  %5.1f dB on a phone, peak %.2f" % (name, seconds, phone_loudness(x), np.abs(x).max()))


L = layer
# what hit: two takes of each, so that it never sounds like a machine
make("hit_none_1", 0.30, -19, L("hit_none_2", 1, FULL, 0.07), L("hit_earth_2", 0.25, CRACK, 0.03))
make("hit_none_2", 0.30, -19, L("hit_none_1", 1, FULL, 0.06, 2.5), L("hit_none_2", 0.5, CRACK, 0.04))
make("hit_fire_1", 0.42, -19, L("hit_fire_2", 1, THIN, 0.13), L("hit_none_2", 0.5, FULL, 0.05))
make("hit_fire_2", 0.42, -19, L("hit_fire_1", 1, THIN, 0.12, 2.5), L("shot_fire", 0.6, THIN, 0.12), L("hit_none_2", 0.5, FULL, 0.05))
make("hit_earth_1", 0.40, -18, L("hit_earth_2", 1, FULL, 0.12), L("hit_none_2", 0.6, FULL, 0.06))
make("hit_earth_2", 0.40, -18, L("hit_earth_1", 1, FULL, 0.12, 2), L("hit_earth_2", 0.5, CRACK, 0.05, pitch=0.9))
make("hit_air_1", 0.32, -20, L("hit_air_2", 1, PLAIN, 0.10), L("hit_none_2", 0.55, FULL, 0.045))
make("hit_air_2", 0.32, -20, L("hit_air_2", 1, PLAIN, 0.09, pitch=0.84), L("swing_dark", 0.5, THIN, 0.08), L("hit_none_2", 0.5, FULL, 0.045))
make("hit_water_1", 0.42, -19, L("hit_water_2", 1, FULL, 0.14), L("hit_none_2", 0.45, FULL, 0.05))
make("hit_water_2", 0.42, -19, L("hit_water_1", 1, FULL, 0.14), L("hit_water_2", 0.5, CRACK, 0.05, pitch=1.15))
make("hit_lumen_1", 0.50, -20, L("hit_light_2", 0.8, PLAIN, 0.16, pitch=0.8), L("hit_light_1", 0.6, THIN, 0.12), L("hit_none_2", 0.45, FULL, 0.05))
make("hit_lumen_2", 0.50, -20, L("hit_light_2", 0.8, PLAIN, 0.14, pitch=0.67), L("hit_none_2", 0.5, FULL, 0.05))
make("hit_dark_1", 0.42, -19, L("hit_dark_2", 1, PLAIN, 0.11, pitch=0.75), L("hit_dark_1", 0.7, THIN, 0.09, 2.5), L("hit_none_2", 0.45, FULL, 0.05))
make("hit_dark_2", 0.42, -19, L("hit_dark_2", 1, PLAIN, 0.10, pitch=0.62), L("hit_none_1", 0.7, FULL, 0.06, 2.5))
# how hard: put on top of the one above
make("heavy_1", 0.60, -15, L("heavy_3", 1, FULL, 0.14, 2.2), L("heavy_2", 0.8, FULL, 0.10, 2), L("hit_earth_2", 0.5, CRACK, 0.05))
make("heavy_2", 0.60, -15, L("heavy_2", 1, FULL, 0.14, 2.2), L("heavy_1", 0.7, FULL, 0.10, 3, start=0.6), L("slam_2", 0.5, THIN, 0.10), L("hit_earth_2", 0.5, CRACK, 0.05, pitch=0.9))
make("huge", 1.20, -12, L("huge_2", 1, FULL, 0.34, 2.5), L("huge", 0.8, FULL, 0.30, 4), L("heavy_3", 0.8, FULL, 0.12, 2), L("hit_earth_2", 0.7, CRACK, 0.06))
make("ko", 2.40, -11, L("ko_2", 1, FULL, 0.70, 2.5), L("ko", 0.7, FULL, 0.70, 4), L("heavy_2", 0.8, FULL, 0.14, 2), L("hit_earth_2", 0.7, CRACK, 0.06))
make("block", 0.45, -18, L("block_1", 1, PLAIN, 0.14), L("hit_none_2", 0.5, FULL, 0.05))
make("slam", 0.90, -14, L("slam_2", 1, FULL, 0.24, 2), L("slam", 0.8, FULL, 0.18, 2.5), L("hit_earth_2", 0.6, CRACK, 0.06))
make("stun", 0.75, -22, L("stun", 1, PLAIN))
make("rock_break", 0.95, -16, L("rock_break_2", 1, FULL, 0.24, 2.5), L("rock_break", 0.5, THIN, 0.22, 2.5), L("hit_earth_2", 0.7, CRACK, 0.10))
make("deflect", 0.45, -20, L("block_1", 0.6, CRACK, 0.10, pitch=1.3), L("shot_air", 1, THIN, 0.14))
# what is used
make("dodge", 0.40, -24, L("dodge", 1, THIN), attack=0.004)
make("shield_up", 0.80, -23, L("shield_up", 1, PLAIN), attack=0.004)
for e in ("fire", "earth", "air", "water", "lumen", "dark"):
    make("cast_" + e, 0.85, -23, L("cast_" + e, 1, THIN, 0.35, hold=0.30, start=0.35, pitch=0.45 if e == "lumen" else 1.0), attack=0.006)
    make("blast_" + e, 0.60, -19, L("boom_" + e, 1, FULL, 0.17, 2.2, start=0.5), L("hit_none_2", 0.5, FULL, 0.06))
    make("boom_" + e, 1.40 if e == "lumen" else 1.80, -13, L("boom_" + e, 1, FULL, 0.55, 2.2, hold=0.15, start=0.5), L("heavy_3", 0.6, FULL, 0.12, 2), L("hit_earth_2", 0.35, CRACK, 0.06))
for e in ("fire", "water", "lumen", "air"):
    make("shot_" + e, 0.40, -27, L("shot_" + e, 1, THIN, 0.14, pitch=0.28 if e == "lumen" else 1.0), attack=0.002)
for e in ("earth", "dark"):
    make("shot_" + e, 0.42, -26, L("swing_" + e, 1, THIN), attack=0.004)
for hero in ("iskrak", "glazomir", "szkwalia", "perlosz", "switka", "zgliszcz", "velmo", "fulmi", "kettlo", "rootusk", "umbrelle", "basalda", "rimvald", "glimra", "tarkana", "sirrok", "ossandra", "benthra", "aurelin", "morvane", "mirello", "carmesine", "tidara"):
    make("hurt_" + hero, 0.60, -20, L("hurt_" + hero, 1, PLAIN if hero != "glazomir" else THIN, 0.30, hold=0.20), attack=0.004)
# passives and unique cards (passives.gd)
make("thunder", 0.90, -17, L("thunder", 1, FULL, 0.25, 2.2, hold=0.10), L("hit_none_2", 0.4, FULL, 0.05))
make("boil", 2.20, -15, L("boil", 1, PLAIN, start=0.15), attack=0.01)
make("steam", 1.20, -23, L("steam", 1, PLAIN, 0.45, hold=0.3), attack=0.006)
make("roots", 0.70, -20, L("roots", 1, FULL, 0.22, 2))
make("swap", 0.90, -20, L("swap", 1, PLAIN, 0.40, hold=0.2), attack=0.004)
make("lava_splash", 1.10, -18, L("lava_splash", 1, FULL, 0.35, 2.2, hold=0.10), L("hit_none_2", 0.5, FULL, 0.06))
make("lava_cools", 0.90, -24, L("lava_cools", 1, THIN, 0.35, hold=0.15), attack=0.004)
make("ice_crack", 1.10, -19, L("ice_crack", 1, FULL, 0.40, 2, hold=0.10))
make("ice_shatter", 0.90, -18, L("ice_shatter", 1, FULL, 0.30, 2, hold=0.05), L("hit_none_2", 0.4, FULL, 0.05))
make("crystal_lands", 1.20, -18, L("crystal_lands", 1, FULL, 0.45, 2, hold=0.08), L("hit_earth_2", 0.5, FULL, 0.06))
make("crystal_split", 0.45, -24, L("crystal_split", 1, PLAIN, 0.16, hold=0.06))
make("crystal_rays", 1.20, -18, L("crystal_rays", 1, PLAIN, 0.5, hold=0.35, start=0.15), attack=0.006)
make("crystal_shatter", 1.50, -14, L("crystal_shatter", 1, FULL, 0.5, 2.2, hold=0.12), L("heavy_3", 0.6, FULL, 0.12, 2))
make("absolute_zero", 1.60, -18, L("absolute_zero", 1, PLAIN), attack=0.006)
make("stolen", 0.50, -22, L("stolen", 1, PLAIN, 0.25, hold=0.15))
make("rise", 1.30, -15, L("rise", 1, FULL, 0.5, 2.2, hold=0.4, start=0.15), attack=0.01)
make("sun_burst", 1.20, -15, L("sun_burst", 1, FULL, 0.40, 2.2, hold=0.10), L("hit_none_2", 0.5, FULL, 0.06))
make("sun_fist", 0.90, -16, L("sun_fist", 1, FULL, 0.28, 2.2, hold=0.10), L("heavy_2", 0.5, FULL, 0.10, 2))
make("sand_dive", 0.90, -21, L("sand_dive", 1, PLAIN, 0.35, hold=0.25), attack=0.004)
make("sand_burst", 1.00, -17, L("sand_burst", 1, FULL, 0.32, 2.2, hold=0.08), L("hit_earth_2", 0.5, FULL, 0.06))
make("bone_chain", 0.90, -20, L("bone_chain", 1, PLAIN, 0.35, hold=0.20), attack=0.003)
make("high_note", 1.55, -21, L("high_note", 1, PLAIN, 0.35, hold=1.10), attack=0.03)
make("note_burst", 1.10, -15, L("note_burst", 1, FULL, 0.40, 2.2, hold=0.10), L("hit_none_2", 0.4, FULL, 0.06))
make("brush_stroke", 0.90, -22, L("brush_stroke", 1, PLAIN, 0.30, hold=0.30), attack=0.005)
make("aurora_falls", 1.50, -20, L("aurora_falls", 1, PLAIN, 0.50, hold=0.60), attack=0.02)
make("aurora_burst", 1.50, -14, L("aurora_burst", 1, FULL, 0.50, 2.2, hold=0.15), L("heavy_3", 0.6, FULL, 0.12, 2))
make("dream_claws", 0.80, -18, L("dream_claws", 1, FULL, 0.25, 2, hold=0.12), attack=0.002)
make("night_falls", 1.70, -17, L("night_falls", 1, PLAIN, 0.55, hold=0.70), attack=0.02)
make("night_eyes", 0.60, -20, L("night_eyes", 1, PLAIN, 0.25, hold=0.20), attack=0.004)
make("nightmare", 1.00, -17, L("nightmare", 1, FULL, 0.35, 2, hold=0.25), attack=0.006)
make("mirror_double", 1.10, -20, L("mirror_double", 1, PLAIN, 0.40, hold=0.35), attack=0.006)
make("mirror_breaks", 1.00, -17, L("mirror_breaks", 1, FULL, 0.32, 2, hold=0.10), L("hit_none_2", 0.4, FULL, 0.05))
make("role_taken", 0.60, -23, L("role_taken", 1, PLAIN, 0.28, hold=0.20), attack=0.004)
make("ruby_bats", 1.10, -19, L("ruby_bats", 1, PLAIN, 0.40, hold=0.45), attack=0.006)
make("ruby_falls", 0.60, -24, L("ruby_falls", 1, PLAIN, 0.28, hold=0.15), attack=0.003)
make("ruby_taken", 0.70, -21, L("ruby_taken", 1, PLAIN, 0.30, hold=0.25), attack=0.006)
make("red_moon", 2.20, -18, L("red_moon", 1, PLAIN, 0.70, hold=1.0), attack=0.02)
make("wave_ride", 1.00, -20, L("wave_ride", 1, PLAIN, 0.38, hold=0.35), attack=0.01)
make("brumbo_charge", 1.30, -17, L("brumbo_charge", 1, FULL, 0.45, hold=0.60), attack=0.006)
make("tidara_jumps", 1.20, -19, L("tidara_jumps", 1, PLAIN, 0.40, hold=0.60), attack=0.006)
make("mirrors_rise", 1.50, -18, L("mirrors_rise", 1, PLAIN, 0.50, hold=0.60), attack=0.01)
make("bones_return", 0.80, -21, L("bones_return", 1, PLAIN, 0.30, hold=0.20), attack=0.004)
