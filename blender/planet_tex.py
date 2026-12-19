"""Texturas do planeta por frame (rodam no Python normal, não no Blender).
uso: python blender/planet_tex.py spec.json  -> escreve spec['tex_dir']/{c,e,r,cl}_NNNN.png e h.png"""
import json, os, sys
import numpy as np
import cv2

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from norak.core import *  # noqa
from norak.planet import World, era_params


class World3(World):
    def layers(self, p, ash=0.0):
        r, m, alat = self.r, self.m, self.alat
        ocean = max(p["ocean"], 0.0001)
        sea = r < ocean
        depth = clamp((ocean - r) / ocean)
        col = lerp(np.array([70, 190, 225], np.float32), np.array([20, 70, 170], np.float32), (depth ** 0.55)[..., None])
        for key, tint in (("purple", (120, 60, 170)), ("green", (40, 170, 110)), ("rust", (150, 60, 40))):
            col = lerp(col, np.array(tint, np.float32), clamp(p[key] * 0.85))
        e = clamp((r - ocean) / (1 - ocean + 1e-6))
        rock = lerp(np.array([70, 62, 62], np.float32), np.array([125, 112, 105], np.float32), e[..., None])
        veg = p["veg"] * smoothstep(0.18, 0.40, m * (1.15 - 0.45 * alat) + 0.1 * (1 - e))
        green = lerp(np.array([25, 135, 55], np.float32), np.array([110, 175, 65], np.float32), clamp(e * 1.5)[..., None])
        land = lerp(rock, green, veg[..., None])
        dry = p["desert"] * smoothstep(0.38, 0.6, 1 - m + 0.25 * (1 - alat) - 0.2 * e)
        land = lerp(land, np.array([218, 158, 70], np.float32), clamp(dry)[..., None] * (1 - 0.6 * veg[..., None]))
        land = lerp(land, np.array([205, 205, 210], np.float32), smoothstep(0.82, 0.97, e)[..., None])
        col = np.where(sea[..., None], col, land)
        emis = np.zeros_like(col)
        lava = p["lava"]
        if lava > 0.01:
            col = lerp(col, np.array([34, 26, 28], np.float32), min(lava * 1.4, 1.0))
            crack = smoothstep(0.80, 0.93, self.rid) * lava
            glow = smoothstep(0.55, 0.98, self.rid) * lava * 0.55 + crack
            emis = glow[..., None] * np.array([255, 120, 20], np.float32)
        ice = p["ice"]
        if ice > 0.005:
            line = 1.0 - ice * 0.95
            im = smoothstep(line - 0.06, line + 0.06, alat + (self.j - 0.5) * 0.28)
            col = lerp(col, np.array([236, 244, 255], np.float32), im[..., None])
            sea = sea & (im < 0.5)
        if ash > 0:
            col = lerp(col, np.array([60, 48, 44], np.float32), ash * 0.65)
        cm = smoothstep(1 - p["cloud"] * 0.75 - 0.08, 1 - p["cloud"] * 0.75 + 0.12, self.c)
        if ash > 0:
            cm = clamp(cm + ash * 0.7 * smoothstep(0.35, 0.6, self.c))
        rough = np.where(sea, 0.16, 0.85).astype(np.float32)
        return col, emis, rough, cm


def save(path, a):
    cv2.imwrite(path, np.clip(a, 0, 255).astype(np.uint8))


def main():
    spec = json.load(open(sys.argv[1]))
    p = spec["p"]
    td = spec["tex_dir"]
    os.makedirs(td, exist_ok=True)
    nf = max(1, int(round(spec["dur"] * spec["fps_r"])))
    only = spec.get("only_k")
    wd = World3(seed=11, w=1536, h=768)
    save(f"{td}/h.png", wd.r * 255)
    yr = p.get("year", 3.0)
    step = 1 if nf < 60 else 2
    last = None
    for f in range(nf):
        k = f / max(1, nf - 1)
        if f % step and f != nf - 1 and not only:
            # repete o anterior: copia por link
            for key in ("c", "e", "r", "cl"):
                src = f"{td}/{key}_{f - 1:04d}.png"
                dst = f"{td}/{key}_{f:04d}.png"
                if os.path.exists(src):
                    os.symlink(os.path.abspath(src), dst) if not os.path.exists(dst) else None
            continue
        year = yr[0] + (yr[1] - yr[0]) * ((k * k * (3 - 2 * k)) if p.get("ease") else k) if isinstance(yr, list) else yr
        ep = era_params(year)
        for kk, v in p.get("over", {}).items():
            ep[kk] = v[0] + (v[1] - v[0]) * k if isinstance(v, list) else v
        ash = p.get("ash", 0.0)
        ash = ash[0] + (ash[1] - ash[0]) * k if isinstance(ash, list) else ash
        col, emis, rough, cm = wd.layers(ep, ash)
        save(f"{td}/c_{f:04d}.png", col[..., ::-1])
        save(f"{td}/e_{f:04d}.png", emis[..., ::-1])
        save(f"{td}/r_{f:04d}.png", rough * 255)
        save(f"{td}/cl_{f:04d}.png", cm * 255)
    print("TEX ok", nf)


main()
