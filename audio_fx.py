"""
Musique de fond et bruitages, fabriques entierement par le programme (aucun droit d'auteur).

Musique : nappes, basse, batterie douce et arpeges, sur des suites d'accords en la mineur.
L'ambiance change selon la partie de la video (scenes.json -> "music").
Bruitages : "whoosh" sur les transitions, "pop" quand un texte apparait,
"impact" quand un chiffre s'arrete, "montee" avant les chapitres.
"""

import math
import wave

import numpy as np
from scipy.signal import butter, lfilter

SR = 44100
BPM = 96
BEAT = 60 / BPM
BAR = BEAT * 4

PROGRESSIONS = {
    "tense": [(57, "m"), (53, ""), (48, ""), (55, "")],       # Am F C G
    "build": [(57, "m"), (53, ""), (48, ""), (55, "")],
    "peak": [(57, "m"), (53, ""), (48, ""), (55, "")],
    "dark": [(57, "m"), (50, "m"), (57, "m"), (52, "")],      # Am Dm Am E
    "calm": [(57, "m"), (53, ""), (60, ""), (55, "")],
}
# volume de chaque instrument selon l'ambiance : nappe, basse, grosse caisse, charleston, arpege
MIX = {
    "calm": (0.9, 0.3, 0.0, 0.0, 0.25),
    "tense": (0.8, 0.6, 0.45, 0.3, 0.35),
    "build": (0.8, 0.75, 0.7, 0.45, 0.6),
    "peak": (0.85, 0.85, 0.9, 0.55, 0.75),
    "dark": (0.85, 0.65, 0.35, 0.15, 0.2),
}


def midi(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def chord_notes(root, kind):
    third = 3 if kind == "m" else 4
    return [root, root + third, root + 7]


def lowpass(x, cut):
    b, a = butter(2, cut / (SR / 2), "low")
    return lfilter(b, a, x)


def highpass(x, cut):
    b, a = butter(2, cut / (SR / 2), "high")
    return lfilter(b, a, x)


def bandpass(x, lo, hi):
    b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], "band")
    return lfilter(b, a, x)


def saw(freq, n, phase=0.0):
    t = np.arange(n) / SR
    return 2 * ((freq * t + phase) % 1.0) - 1


def env_adsr(n, a, r):
    e = np.ones(n)
    na, nr = min(n, int(a * SR)), min(n, int(r * SR))
    if na:
        e[:na] = np.linspace(0, 1, na)
    if nr:
        e[-nr:] *= np.linspace(1, 0, nr)
    return e


def add(buf, start, sig):
    i = int(start * SR)
    if i >= len(buf) or i + len(sig) <= 0:
        return
    j = min(len(buf), i + len(sig))
    if i < 0:
        sig, i = sig[-i:], 0
    buf[i:j] += sig[:j - i]


# ---------------------------------------------------------------- musique

def mood_at(music, p):
    mood = "tense"
    for m in music:
        if p >= m["p"]:
            mood = m["mood"]
    return mood


def build_music(moods_per_bar, n):
    pad, bass, kick, hat, arp = (np.zeros(n) for _ in range(5))
    rnd = np.random.default_rng(1)
    for b, mood in enumerate(moods_per_bar):
        t0 = b * BAR
        prog = PROGRESSIONS[mood]
        root, kind = prog[b % 4]
        notes = chord_notes(root, kind)
        nb = int(BAR * SR) + int(0.8 * SR)
        # nappe : dents de scie desaccordees, filtrees
        sig = np.zeros(nb)
        for m in notes + [notes[0] + 12]:
            for det in (-0.12, 0.12):
                sig += saw(midi(m) * (1 + det / 100), nb, rnd.random())
        sig = lowpass(sig, 900 if mood != "dark" else 600) * env_adsr(nb, 0.5, 0.9) * 0.06
        add(pad, t0, sig)
        # basse : pulsation en croches
        for k in range(8):
            nn = int(BEAT / 2 * SR)
            tt = np.arange(nn) / SR
            f0 = midi(root - 24)
            s = np.sin(2 * np.pi * f0 * tt) * np.exp(-tt * 7) + 0.3 * np.sin(4 * np.pi * f0 * tt) * np.exp(-tt * 12)
            add(bass, t0 + k * BEAT / 2, s * (0.28 if k % 2 == 0 else 0.18))
        # grosse caisse
        hits = [0, 2] if mood in ("tense", "dark") else [0, 1, 2, 3]
        for k in hits:
            nn = int(0.4 * SR)
            tt = np.arange(nn) / SR
            freq = 45 + 85 * np.exp(-tt * 30)
            s = np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-tt * 9)
            add(kick, t0 + k * BEAT, s * 0.5)
        # charleston
        for k in range(8):
            nn = int(0.06 * SR)
            s = highpass(rnd.normal(0, 1, nn), 7000) * np.exp(-np.arange(nn) / SR * 70)
            add(hat, t0 + k * BEAT / 2 + BEAT / 4, s * (0.12 if k % 2 else 0.07))
        # arpege
        seq = [0, 1, 2, 3, 2, 1, 2, 3] * 2
        tones = [notes[0] + 12, notes[1] + 12, notes[2] + 12, notes[0] + 24]
        for k, idx in enumerate(seq):
            nn = int(0.3 * SR)
            tt = np.arange(nn) / SR
            f0 = midi(tones[idx])
            tri = 2 * np.abs(2 * ((f0 * tt) % 1) - 1) - 1
            add(arp, t0 + k * BEAT / 4, lowpass(tri, 3500) * np.exp(-tt * 10) * 0.09)
    return pad, bass, kick, hat, arp


def mix_curve(moods_per_bar, n, layer):
    pts = np.array([MIX[m][layer] for m in moods_per_bar] + [MIX[moods_per_bar[-1]][layer]])
    x = np.arange(len(pts)) * BAR * SR
    curve = np.interp(np.arange(n), x, pts)
    k = int(SR * 1.0)  # transitions douces
    if len(curve) > k:
        curve = np.convolve(curve, np.ones(k) / k, mode="same")
    return curve


# ---------------------------------------------------------------- bruitages

def whoosh(strength=1.0):
    n = int(0.55 * SR)
    noise = np.random.default_rng(7).normal(0, 1, n)
    tt = np.arange(n) / SR
    env = np.sin(np.pi * np.clip(tt / 0.55, 0, 1)) ** 2
    lo = bandpass(noise, 200, 900) * np.clip(1 - tt / 0.4, 0, 1)
    hi = bandpass(noise, 1500, 6000) * np.clip(tt / 0.3, 0, 1)
    return (lo * 0.9 + hi * 0.5) * env * 0.35 * strength


def pop(strength=1.0):
    n = int(0.09 * SR)
    tt = np.arange(n) / SR
    f = 950 - 3500 * tt
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 45)
    return s * 0.22 * strength


def impact(strength=1.0):
    n = int(1.0 * SR)
    tt = np.arange(n) / SR
    sub = np.sin(2 * np.pi * (48 + 40 * np.exp(-tt * 12)) * tt) * np.exp(-tt * 4)
    nz = lowpass(np.random.default_rng(3).normal(0, 1, n), 1200) * np.exp(-tt * 18)
    return (sub * 0.6 + nz * 0.25) * strength


def riser(length=1.4):
    n = int(length * SR)
    tt = np.arange(n) / SR
    nz = highpass(np.random.default_rng(5).normal(0, 1, n), 2500) * (tt / length) ** 2 * 0.25
    tone = np.sin(2 * np.pi * np.cumsum(220 + 700 * (tt / length) ** 2) / SR) * (tt / length) ** 2 * 0.08
    return nz + tone


def sfx_events(shots):
    ev = []
    prev_kind = None
    for sh in shots:
        s, t0, cues = sh["spec"], sh["t0"], sh["cues"]
        kind = next((k for k in ("hf", "boxes", "bars", "cols", "line", "news", "screen", "collage", "card", "map", "phone",
                                 "timeline", "split", "words", "count", "title", "img") if k in s), "img")
        if kind == "title":
            ev.append((t0 - 1.4, "riser", 0.8))
            ev.append((t0, "impact", 0.7))
            ev.append((t0, "whoosh", 1.0))
        elif kind == "hf":
            ev.append((t0 - 0.12, "whoosh", 0.8))
        elif kind in ("split", "map", "count", "bars", "cols", "line", "news", "screen", "collage", "card", "phone",
                      "boxes", "timeline") or prev_kind == "title":
            ev.append((t0 - 0.12, "whoosh", 0.7))
        elif kind in ("img", "words"):
            ev.append((t0 - 0.1, "whoosh", 0.35))
        if s.get("label"):
            ev.append((t0 + cues.get("label", 0.15) + 0.1, "pop", 0.8))
        if s.get("big"):
            ev.append((t0 + cues.get("big", 0.25), "pop", 1.2))
        if s.get("x"):
            ev.append((t0 + cues.get("x", 0.3), "impact", 0.6))
        if kind == "count":
            c = s["count"]
            land = cues.get("count", 0.2) + 0.35
            st = min(0.1, land)
            ln = min(max(c.get("time", 1.8), land - st), max(0.3, (sh["t1"] - t0) * 0.85 - st))
            ev.append((t0 + st + ln * 0.9, "impact", 0.8))
        if kind == "words":
            for k in range(len(s["words"])):
                ev.append((t0 + cues.get(f"w{k}", 0.15 + 0.5 * k), "pop", 1.0))
        if kind == "cols":
            for k in range(len(s["cols"])):
                ev.append((t0 + cues.get(f"c{k}", 0.2 + 0.35 * k), "pop", 1.0))
        if kind == "map":
            for k in range(len(s["map"].get("pins", []))):
                ev.append((t0 + cues.get(f"p{k}", 0.3 + 0.4 * k), "pop", 0.9))
        if kind == "line":
            crash = s.get("crash", len(s["line"]))
            for k in range(len(s["line"])):
                tk = t0 + cues.get(f"p{k}", 0.25 + k * 0.6)
                ev.append((tk, "impact" if k == crash else "pop", 1.2 if k == crash else 0.8))
        if kind == "news":
            ev.append((t0 + cues.get("mark", 0.6), "pop", 1.0))
        if kind == "screen":
            ev.append((t0 + cues.get("mark", 1.9), "pop", 0.9))
        if kind == "collage":
            for k in range(len(s["collage"])):
                ev.append((t0 + cues.get(f"c{k}", 0.05 + 0.35 * k), "pop", 0.8))
        if kind == "card" and s.get("circle"):
            ev.append((t0 + cues.get("circle", 0.6), "whoosh", 0.6))
        if s.get("style") == "stamp" and s.get("big"):
            ev.append((t0 + cues.get("big", 0.05), "impact", 1.3))
        if s.get("drop"):
            ev.append((t0, "impact", 1.1))
        for fx in s.get("sfx", []):   # bruitages demandes par une animation : [type, repere ou secondes, force]
            k, at = fx[0], fx[1]
            tt = cues.get(at, 0.5) if isinstance(at, str) else float(at)
            ev.append((t0 + tt, k, fx[2] if len(fx) > 2 else 1.0))
        prev_kind = kind
    # debut calme : pendant les 25 premieres secondes, seulement les gros impacts, et moins forts
    ev = [e if e[0] >= 25 else (e[0], e[1], e[2] * 0.5) for e in ev if e[0] >= 25 or e[1] == "impact"]
    return ev


def build_bed(scenes, shots, duration, out_path):
    n = int((duration + 1) * SR)
    music = scenes.get("music") or [{"p": 1, "mood": "tense"}]
    # ambiance de chaque mesure, d'apres le paragraphe en cours
    starts = sorted((sh["t0"], sh["p"]) for sh in shots)
    n_bars = int(math.ceil(duration / BAR)) + 1
    moods = []
    for b in range(n_bars):
        t = b * BAR
        p = 1
        for t0, pp in starts:
            if t0 <= t:
                p = pp
        moods.append(mood_at(music, p))
    layers = build_music(moods, n + int(2 * SR))
    mus = np.zeros(n)
    for li, layer in enumerate(layers):
        mus += layer[:n] * mix_curve(moods, n, li)
    # entree et sortie en fondu
    fade = int(2 * SR)
    mus[:fade] *= np.linspace(0, 1, fade)
    mus[-fade * 2:] *= np.linspace(1, 0, fade * 2)
    mus = mus / (np.abs(mus).max() + 1e-9) * 0.07 * scenes.get("music_volume", 1.0)  # ~14 dB sous la voix

    # coupures de musique juste avant les grandes revelations
    for sh in shots:
        if sh["spec"].get("drop"):
            a, b = int(max(0, sh["t0"] - 0.75) * SR), int(sh["t0"] * SR)
            r = int(0.08 * SR)
            if b - a > 2 * r:
                mus[a:a + r] *= np.linspace(1, 0, r)
                mus[a + r:b] = 0
                up = min(int(0.05 * SR), n - b)
                mus[b:b + up] *= np.linspace(0, 1, up)

    fx = np.zeros(n)
    makers = {"whoosh": whoosh, "pop": pop, "impact": impact}
    for t, kind, s in sfx_events(shots):
        sig = riser() * s if kind == "riser" else makers[kind](s)
        add(fx, t, sig)
    fx *= 0.12 * scenes.get("sfx_volume", 1.0)

    mix = np.clip(mus + fx, -1, 1)
    stereo = np.stack([mix, mix], 1)
    with wave.open(str(out_path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((stereo * 32767).astype(np.int16).tobytes())
