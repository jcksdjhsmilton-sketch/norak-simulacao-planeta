"""Trilha sonora e efeitos 100% sintetizados (sem arquivos externos) + mixagem."""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
import wave

SR = 44100


def _lp(x, f, order=2):
    return sosfilt(butter(order, f, "low", fs=SR, output="sos"), x)


def _hp(x, f, order=2):
    return sosfilt(butter(order, f, "high", fs=SR, output="sos"), x)


def _bp(x, lo, hi):
    return sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), x)


def _t(d):
    return np.arange(int(d * SR)) / SR


def _env(n, a=0.01, r=0.2):
    e = np.ones(n)
    na, nr = max(1, int(a * SR)), max(1, int(r * SR))
    e[:na] = np.linspace(0, 1, na)
    e[-nr:] = np.minimum(e[-nr:], np.linspace(1, 0, nr))
    return e


def reverb(x, secs=1.6, mix=0.25, seed=0):
    rng = np.random.default_rng(seed)
    n = int(secs * SR)
    ir = rng.standard_normal(n) * np.exp(-np.linspace(0, 6, n))
    ir = _lp(ir, 3500)
    wet = fftconvolve(x, ir)[: len(x)]
    wet /= (np.abs(wet).max() + 1e-9) / (np.abs(x).max() + 1e-9)
    return x * (1 - mix) + wet * mix


# ---------------------------------------------------------------- SFX
def sfx(name, seed=0):
    rng = np.random.default_rng(seed)
    if name == "pop":
        t = _t(0.12)
        f = 900 * np.exp(-t * 18) + 200
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30) * 0.6
    if name == "tick":
        t = _t(0.03)
        return np.sin(2 * np.pi * 1700 * t) * np.exp(-t * 220) * 0.5
    if name == "blip":
        t = _t(0.09)
        return np.sign(np.sin(2 * np.pi * 1300 * t)) * np.exp(-t * 30) * 0.18
    if name == "chime":
        t = _t(1.6)
        return (np.sin(2 * np.pi * 880 * t) + 0.5 * np.sin(2 * np.pi * 1320 * t) + 0.25 * np.sin(2 * np.pi * 1760 * t)) * np.exp(-t * 3.2) * 0.25
    if name == "boom":
        t = _t(3.2)
        f = 110 * np.exp(-t * 1.6) + 28
        body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.4)
        nz = _lp(rng.standard_normal(len(t)), 500) * np.exp(-t * 2.2)
        return np.tanh((body * 1.4 + nz * 1.2)) * 0.95
    if name == "rumble":
        t = _t(4.0)
        return _lp(rng.standard_normal(len(t)), 90, 3) * 6 * np.minimum(1, t) * np.exp(-t * 0.5) * 0.9
    if name == "whoosh":
        t = _t(1.6)
        n = rng.standard_normal(len(t))
        out = np.zeros(len(t))
        for i, (lo, hi) in enumerate(((300, 900), (900, 2500), (2500, 6000))):
            out += _bp(n, lo, hi) * np.sin(np.pi * np.clip((t - 0.15 * i) / 1.2, 0, 1)) ** 2 * (0.5 / (i + 1))
        return out * 1.2
    if name == "sting":
        t = _t(2.4)
        a = np.sin(2 * np.pi * 220 * t) + np.sin(2 * np.pi * 261.6 * t * 1.0595) + 0.5 * np.sin(2 * np.pi * 110 * t)
        return a * np.exp(-t * 1.6) * 0.3
    if name == "heart":
        t = _t(0.7)
        b = np.sin(2 * np.pi * 55 * t) * np.exp(-t * 18)
        b2 = np.zeros_like(t)
        k = int(0.22 * SR)
        b2[k:] = (np.sin(2 * np.pi * 48 * t[: len(t) - k]) * np.exp(-t[: len(t) - k] * 20)) * 0.7
        return (b + b2) * 0.9
    if name == "glow":
        t = _t(1.8)
        f = 520 * (1 + 0.5 * np.minimum(1, t))
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * np.clip(t / 1.8, 0, 1)) ** 2 * 0.22
    if name == "splash":
        t = _t(0.5)
        return _bp(rng.standard_normal(len(t)), 800, 5000) * np.exp(-t * 9) * 0.35
    raise KeyError(name)


# ---------------------------------------------------------------- MÚSICA
SCALES = {
    "wonder": [0, 2, 4, 7, 9],
    "space": [0, 3, 5, 7, 10],
    "tense": [0, 1, 5, 7, 8],
    "water": [0, 2, 3, 7, 9],
}
PROG = {
    "wonder": [0, 5, 3, 4],
    "space": [0, 3, 5, 3],
    "tense": [0, 1, 0, 6],
    "water": [0, 3, 0, 5],
}
ROOT = {"wonder": 55.0, "space": 49.0, "tense": 46.25, "water": 51.9}


def pluck(f, d=1.2):
    t = _t(d)
    s = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) + 0.12 * np.sin(2 * np.pi * 3 * f * t)) * np.exp(-t * 3.3)
    s[:200] *= np.linspace(0, 1, 200)
    return s


def pad(freqs, d):
    t = _t(d)
    out = np.zeros_like(t)
    for f in freqs:
        for det in (-0.4, 0.0, 0.5):
            out += np.sin(2 * np.pi * (f + det) * t + det)
        out += 0.3 * np.sin(2 * np.pi * 2 * f * t)
    lfo = 0.75 + 0.25 * np.sin(2 * np.pi * 0.11 * t)
    out *= lfo
    out *= np.minimum(1, np.minimum(t / (d * 0.3), (d - t) / (d * 0.3)))
    return out / (len(freqs) * 3)


def music(mood, dur, seed=0):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    sc = SCALES[mood]
    root = ROOT[mood]
    chord_len = 8.0
    prog = PROG[mood]
    nch = int(np.ceil(dur / chord_len)) + 1
    out = np.zeros(int((nch * chord_len + chord_len + 4) * SR))
    for c in range(nch):
        deg = sc[prog[c % 4] % len(sc)]
        base = root * 2 ** (deg / 12)
        freqs = [base, base * 2 ** (7 / 12), base * 2 ** (12 / 12), base * 2 ** (16 / 12 if mood != "tense" else 15 / 12)]
        p = pad(freqs, chord_len + 2.0) * 0.55
        s = int(c * chord_len * SR)
        out[s:s + len(p)] += p
        if mood in ("wonder", "water", "space"):
            step = 0.5 if mood != "space" else 1.0
            nt = int(chord_len / step)
            for i in range(nt):
                if rng.random() < 0.7:
                    d2 = sc[rng.integers(len(sc))] + 12 * rng.integers(2, 4)
                    f = root * 2 ** (d2 / 12)
                    pl = pluck(f) * 0.16
                    st = s + int(i * step * SR)
                    out[st:st + len(pl)] += pl
        if mood == "tense":
            k = int(1.0 * SR)
            for i in range(int(chord_len / 1.0)):
                h = sfx("heart") * 0.5
                st = s + i * k
                out[st:st + len(h)] += h
    out = out[:n]
    out = reverb(out, 1.8, 0.28, seed)
    return out / (np.abs(out).max() + 1e-9) * 0.9


# ---------------------------------------------------------------- MIX
def load_wav(path):
    with wave.open(path, "rb") as w:
        assert w.getframerate() == SR and w.getsampwidth() == 2
        ch = w.getnchannels()
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    return x.reshape(-1, ch).mean(1) if ch > 1 else x


def save_wav(path, st):
    x = np.clip(st, -1, 1)
    x = (x * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2 if x.ndim == 2 else 1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(x.tobytes())


def mix(total, voice_parts, sfx_events, mood, seed=0, music_gain=0.22):
    """voice_parts: [(t_inicio, np.array mono)]; sfx_events: [(t, nome, ganho)]"""
    n = int(total * SR)
    voice = np.zeros(n, np.float32)
    for t0, x in voice_parts:
        s = int(t0 * SR)
        e = min(n, s + len(x))
        voice[s:e] += x[: e - s]
    mus = music(mood, total + 1, seed)[:n]
    # ducking: envelope da voz
    env = np.abs(voice)
    env = _lp(env, 3.0, 1)
    env = np.clip(env / (np.percentile(env, 95) + 1e-6), 0, 1)
    mus = mus * music_gain * (1 - 0.55 * env)
    fx = np.zeros(n, np.float32)
    for t, name, g in sfx_events:
        s = sfx(name, seed + int(t * 10))
        a = int(t * SR)
        if a >= n:
            continue
        e = min(n, a + len(s))
        fx[a:e] += s[: e - a] * g
    # voz levemente comprimida
    v = np.tanh(voice * 1.6) / 1.6
    L = v + mus + fx * 0.7
    R = v + np.roll(mus, 220) + fx * 0.7
    st = np.stack([L, R], 1)
    peak = np.abs(st).max()
    if peak > 0.95:
        st = st / peak * 0.95
    return st
