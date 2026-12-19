"""Narração: edge-tts (voz neural masculina pt-BR, sem conta) com cache + legendas .ass"""
import asyncio, hashlib, os, subprocess, re, wave, json
import numpy as np
from .audio import SR

VOICE = os.environ.get("NORAK_VOICE", "pt-BR-AntonioNeural")
RATE = os.environ.get("NORAK_RATE", "+0%")
PITCH = os.environ.get("NORAK_PITCH", "-2Hz")
CACHE = os.environ.get("NORAK_CACHE", "cache/tts")


def _ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)


def dur_of(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", path], capture_output=True, text=True)
    return float(r.stdout.strip())


async def _edge(text, mp3, voice, rate, pitch):
    import edge_tts
    last = None
    for i in range(4):
        try:
            c = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
            await c.save(mp3)
            if os.path.getsize(mp3) > 800:
                return
        except Exception as e:  # noqa
            last = e
            await asyncio.sleep(2 + i * 2)
    raise RuntimeError(f"edge-tts falhou: {last}")


def line_wav(text, chapter, idx):
    """devolve (np.array mono 44.1k, duração)"""
    os.makedirs(CACHE, exist_ok=True)
    key = hashlib.sha1(f"{VOICE}|{RATE}|{PITCH}|{text}".encode()).hexdigest()[:16]
    wav = f"{CACHE}/{key}.wav"
    if not os.path.exists(wav):
        if os.environ.get("NORAK_FAKE_TTS"):
            d = max(1.2, len(text) / 14.5)
            _ff("-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", f"{d:.2f}", "-c:a", "pcm_s16le", wav)
        else:
            mp3 = f"{CACHE}/{key}.mp3"
            asyncio.run(_edge(text, mp3, VOICE, RATE, PITCH))
            _ff("-i", mp3, "-ar", str(SR), "-ac", "1", "-af", "loudnorm=I=-17:TP=-2:LRA=7,silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.05", "-c:a", "pcm_s16le", wav)
    with wave.open(wav, "rb") as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        return x, len(x) / SR


def _ass_time(t):
    h, m = int(t // 3600), int(t % 3600 // 60)
    return f"{h}:{m:02d}:{t % 60:05.2f}"


def phrases(text, maxc=40):
    parts = re.split(r"(?<=[\.\!\?\:;,])\s+", text.strip())
    out, cur = [], ""
    for p in parts:
        if cur and len(cur) + len(p) + 1 > maxc:
            out.append(cur)
            cur = p
        else:
            cur = (cur + " " + p).strip()
    if cur:
        out.append(cur)
    # quebra frases ainda longas
    final = []
    for p in out:
        words = p.split()
        while len(" ".join(words)) > maxc * 1.5:
            k = len(words) // 2
            final.append(" ".join(words[:k]))
            words = words[k:]
        final.append(" ".join(words))
    return final


def write_ass(path, lines_timing, W, H):
    """lines_timing: [(texto, t0, t1)]"""
    size = int(58 * H / 1080)
    hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,DejaVu Sans,{size},&H00FFFFFF,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,{max(2, size // 14)},{max(1, size // 30)},2,{int(W * 0.08)},{int(W * 0.08)},{int(H * 0.07)},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    for text, t0, t1 in lines_timing:
        ph = phrases(text)
        tot = sum(len(p) for p in ph) or 1
        a = t0
        for p in ph:
            d = (t1 - t0) * len(p) / tot
            ev.append(f"Dialogue: 0,{_ass_time(a)},{_ass_time(a + d)},Default,,0,0,0,,{p}")
            a += d
    open(path, "w", encoding="utf-8").write(hdr + "\n".join(ev) + "\n")
