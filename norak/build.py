"""Monta um capítulo: TTS -> linha do tempo -> frames -> áudio -> legendas -> mp4."""
import argparse, os, subprocess, sys, time, json
import numpy as np
import cv2
from .core import *
from . import hud, audio, tts
from .roteiro import by_id, CAPITULOS
from .scenes import SCENES


def val(v, k):
    return lerp(v[0], v[1], k) if isinstance(v, (list, tuple)) else v


def apply_hud(img, h, t, dur, scene):
    k = float(clamp(t / max(dur, 1e-6)))
    if "year" in h:
        gy = val(h["year"], k)
        extra = None
        if "species" in h:
            n = int(val(h["species"], k))
            extra = ("ESPÉCIES " + f"{n:,}".replace(",", "."))
        hud.year_box(img, gy, extra)
    if "speed" in h:
        hud.speed_box(img, int(h["speed"]))
    if "rules" in h:
        hud.rules_box(img, hud.__dict__.get("RULES", None) or ["VULCÕES", "CONTINENTES", "GELO", "ASTEROIDES", "MUTAÇÕES"], int(val(h["rules"], k) + 0.5))
    if "score" in h:
        rows = [(n, int(val(v, k)), c) for n, v, c in h["score"]["rows"]]
        hud.score_box(img, rows, h["score"].get("title"), y=int(30 * S + 70 * S) if "speed" not in h else None)
    if "roulette" in h:
        r = h["roulette"]
        pa = r.get("press_at")
        pressed = pa is not None and t >= pa
        left = r["uses"] - (1 if pressed else 0)
        hud.roulette(img, t - (pa or 0), r["target"], uses_left=left, pressed=pressed, cx=int(W * 0.78), cy=int(H * 0.5))
    for tg in h.get("tags", []):
        if tg["track"] in scene.track:
            x, y = scene.track[tg["track"]]
            hud.tag(img, x, y, tg["label"], tuple(tg.get("color", (255, 220, 60))), ring=tg.get("ring", False))


def fx_apply(img, fx, t):
    for f in fx:
        if f[0] == "flash":
            dt = t - f[1]
            if 0 <= dt < 2.5:
                a = float(np.exp(-dt * 3.2)) * (1 if dt > 0.03 else dt / 0.03)
                img = to_u8(img * (1 - a) + 255 * a)
        elif f[0] == "shake":
            dt = t - f[1]
            if 0 <= dt < f[2]:
                amp = 22 * S * (1 - dt / f[2])
                rng = np.random.default_rng(int(t * 60))
                dx, dy = rng.normal(0, amp / 2, 2)
                M = np.float32([[1, 0, dx], [0, 1, dy]])
                img = cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return img


def timeline(ch, durs):
    lead = 0.6
    starts, ends = [], []
    t = lead
    for i, d in enumerate(durs):
        starts.append(t)
        ends.append(t + d)
        gap = 0.95 if ch["lines"][i].rstrip().endswith("...") else (0.75 if ch["lines"][i].rstrip().endswith(".") else 0.5)
        t = t + d + gap
    total = ends[-1] + 1.2 + ch.get("tail", 0)
    return starts, ends, total


def build(cid, out_dir="out", preview=None, subs=True, quiet=False):
    t_all = time.time()
    ch = by_id(cid)
    os.makedirs(out_dir, exist_ok=True)
    work = f"{out_dir}/work_{ch['id']}"
    os.makedirs(work, exist_ok=True)
    log = (lambda *a: None) if quiet else (lambda *a: print(*a, flush=True))
    # 1) narração
    parts, durs = [], []
    for i, line in enumerate(ch["lines"]):
        x, d = tts.line_wav(line, ch["id"], i)
        parts.append(x)
        durs.append(d)
    starts, ends, total = timeline(ch, durs)
    log(f"[{ch['id']}] narração {sum(durs):.1f}s, vídeo {total:.1f}s")
    # 2) planos
    shots = []
    for j, s in enumerate(ch["shots"]):
        a = ends[-1] + 0.2 if s["frm"] == "tail" else (0.0 if j == 0 else starts[s["frm"]] - 0.15)
        shots.append(dict(a=a, s=s))
    for j, sh in enumerate(shots):
        sh["b"] = shots[j + 1]["a"] if j + 1 < len(shots) else total
    # 3) áudio
    sfx_ev = []
    for sh in shots:
        for ev in sh["s"].get("sfx", []):
            sfx_ev.append((sh["a"] + ev[0], ev[1], 0.9))
    st = audio.mix(total, [(starts[i], parts[i]) for i in range(len(parts))], sfx_ev, ch["mood"], seed=hash(ch["id"]) % 1000)
    wav = f"{work}/audio.wav"
    audio.save_wav(wav, st)
    ass = f"{work}/subs.ass"
    tts.write_ass(ass, [(ch["lines"][i], starts[i], ends[i]) for i in range(len(starts))], W, H)
    # 4) frames
    nframes = int(total * FPS) if not preview else int(min(preview, total) * FPS)
    outp = f"{out_dir}/{ch['id']}.mp4"
    vf = f"ass={ass.replace(':', chr(92) + ':')}" if subs else "null"
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", wav, "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-t", f"{nframes / FPS:.3f}", outp]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    scene_obj, cur, prev_last = None, -1, None
    for fi in range(nframes):
        T = fi / FPS
        j = max(i for i, sh in enumerate(shots) if sh["a"] <= T + 1e-6)
        sh = shots[j]
        if j != cur:
            if scene_obj is not None:
                prev_last = last
            cur = j
            scene_obj = SCENES[sh["s"]["scene"]](sh["s"].get("p", {}), seed=7 + j * 13 + (hash(ch["id"]) % 50))
        tl, dur = T - sh["a"], sh["b"] - sh["a"]
        img = scene_obj.frame(tl, dur)
        img = np.ascontiguousarray(img)
        last = img.copy()
        if prev_last is not None and tl < 0.5:
            a = 1 - tl / 0.5
            img = to_u8(img * (1 - a) + prev_last * a)
        img = fx_apply(img, sh["s"].get("fx", []), tl)
        h = sh["s"].get("hud")
        if h:
            apply_hud(img, h, tl, dur, scene_obj)
        if ch["id"][:2] != "01" and T < 3.4:
            hud.chapter_card(img, ch["titulo"], T - 0.2)
        if T < 0.5:
            img = to_u8(img * (T / 0.5))
        elif T > total - 0.5:
            img = to_u8(img * max(0.0, (total - T) / 0.5))
        pr.stdin.write(img.tobytes())
        if fi % (FPS * 20) == 0:
            log(f"  frame {fi}/{nframes} ({100 * fi / nframes:.0f}%) {time.time() - t_all:.0f}s")
    pr.stdin.close()
    rc = pr.wait()
    if rc != 0:
        raise SystemExit(f"ffmpeg saiu com código {rc}")
    log(f"[{ch['id']}] OK {outp} em {time.time() - t_all:.0f}s ({os.path.getsize(outp) / 1e6:.1f} MB)")
    return outp


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("chapter")
    ap.add_argument("--preview", type=float, default=None)
    ap.add_argument("--out", default="out")
    ap.add_argument("--no-subs", action="store_true")
    a = ap.parse_args()
    build(a.chapter, a.out, a.preview, not a.no_subs)
