"""Cenas: planeta, células, recife, terra firme, noite/caverna."""
import numpy as np
import cv2
from .core import *
from .planet import World, Globe, era_params

_WORLD = {}


def get_globe():
    if "g" not in _WORLD:
        _WORLD["w"] = World(seed=11)
        _WORLD["g"] = Globe(_WORLD["w"], scale=4 if W >= 1600 else 3)
    return _WORLD["g"]


def _pal(n, stops):
    """mapa de cores 256 a partir de paradas [(pos, rgb)]"""
    x = np.linspace(0, 1, 256)
    pos = [p for p, _ in stops]
    return np.stack([np.interp(x, pos, [c[i] for _, c in stops]) for i in range(3)], 1).astype(np.float32)


def tex(seed, stops, octaves=6, base=3, pad=0.0):
    h, w = int(H * 1.3), int(W * 1.3)
    n = fbm2(h, w, seed, octaves, base)
    pal = _pal(256, stops)
    return pal[(n * 255).astype(np.uint8)].astype(np.uint8), n


def crop_scroll(base, ox, oy):
    h, w = base.shape[:2]
    return np.roll(base, (-int(oy) % h, -int(ox) % w), axis=(0, 1))[:H, :W]


class Base:
    def __init__(self, p, seed=1):
        self.p = p
        self.rng = np.random.default_rng(seed)
        self.t = 0.0
        self.track = {}

    def prog(self, t, dur):
        return clamp(t / max(dur, 1e-6))

    def interp(self, v, k):
        return lerp(v[0], v[1], k) if isinstance(v, (list, tuple)) else v


# ---------------------------------------------------------------- PLANETA
class PlanetScene(Base):
    def frame(self, t, dur):
        p = self.p
        k = self.prog(t, dur)
        year = self.interp(p.get("year", 3.0), ease(k) if p.get("ease") else k)
        g = get_globe()
        ep = era_params(year)
        for kk, v in p.get("over", {}).items():
            ep[kk] = self.interp(v, k)
        rot = t * p.get("spin", 0.25) + p.get("rot0", 0.8)
        zoom = self.interp(p.get("zoom", 0.82), ease(k))
        ash = self.interp(p.get("ash", 0.0), k)
        imp = None
        if "impact_at" in p:
            imp = {"t": t - p["impact_at"], "lon": p.get("lon", 0.3), "lat": p.get("lat", 0.1)}
            rot = p.get("rot0", 0.8) + p.get("impact_lon_rot", 0.0) * 0 + t * p.get("spin", 0.05)
            # alinha o ponto de impacto de frente
            rot = np.pi / 2 - p.get("lon", 0.3) + t * 0.02
        cx = self.interp(p.get("cx", 0.5), k)
        im = g.render(t, ep, rot, tilt=p.get("tilt", 0.38), zoom=zoom, cx=cx, ash=ash, impact=imp, moons=p.get("moons", True))
        self.year = year
        return im


# ---------------------------------------------------------------- CÉLULAS / FUNDO DO MAR
class CellScene(Base):
    """mode: vent | shallow | purple | rust | green"""
    MODES = {
        "vent": [(0, (6, 14, 30)), (0.5, (14, 50, 70)), (1, (40, 120, 120))],
        "shallow": [(0, (30, 110, 120)), (0.5, (70, 175, 170)), (1, (150, 225, 200))],
        "purple": [(0, (50, 25, 90)), (0.5, (110, 60, 160)), (1, (170, 110, 200))],
        "green": [(0, (20, 80, 70)), (0.5, (50, 150, 100)), (1, (120, 210, 140))],
        "rust": [(0, (70, 25, 20)), (0.5, (140, 60, 40)), (1, (200, 110, 70))],
    }
    CELLCOL = {
        "yellow": [(245, 215, 90), (250, 190, 90), (240, 140, 120), (250, 230, 140)],
        "mix": [(245, 215, 90), (240, 140, 120), (180, 110, 210), (240, 160, 80), (110, 200, 110)],
        "green": [(110, 210, 100), (80, 180, 90), (150, 220, 110)],
        "purple": [(180, 110, 210), (150, 90, 190), (210, 140, 220)],
    }

    def __init__(self, p, seed=1):
        super().__init__(p, seed)
        mode = p.get("mode", "shallow")
        self.bg, n = tex(seed + 5, self.MODES[mode], 6, 3)
        rid = 1 - np.abs(2 * fbm2(int(H * 1.3), int(W * 1.3), seed + 9, 4, 6) - 1)
        self.caus = (rid ** 6).astype(np.float32)
        self.cells = []
        N0 = p.get("n0", 6)
        for _ in range(N0):
            self.cells.append(self.new_cell(self.rng.random() * W, self.rng.random() * H, 24 * S * (0.7 + self.rng.random() * 0.6), p.get("col", "yellow")))
        self.bub = [(self.rng.random() * W, self.rng.random() * H, self.rng.random() * 3 + 1, self.rng.random() * 40 + 10) for _ in range(p.get("bubbles", 60))]
        self.marked = 0
        self.last = 0.0

    def new_cell(self, x, y, r, colset):
        c = self.CELLCOL[colset][self.rng.integers(len(self.CELLCOL[colset]))]
        return dict(x=x, y=y, r=r, rmax=r * 1.5, c=np.array(c, np.float32), a=self.rng.random() * 6.28, v=self.rng.random() * 25 + 8, ph=self.rng.random() * 6.28, mark=False, g=0.1 + self.rng.random() * 0.2)

    def step(self, dt, k):
        p = self.p
        cap = int(self.interp(p.get("cap", 60), k))
        die = self.interp(p.get("die", 0.0), k)
        for c in self.cells:
            c["a"] += (self.rng.random() - 0.5) * 0.6
            c["x"] = (c["x"] + np.cos(c["a"]) * c["v"] * S * dt) % W
            c["y"] = (c["y"] + np.sin(c["a"]) * c["v"] * S * dt) % H
            c["r"] += c["g"] * p.get("grow", 1.0) * dt * 6 * S
        new = []
        for c in self.cells:
            if c["r"] >= c["rmax"] and len(self.cells) + len(new) < cap:
                c["r"] *= 0.72
                d = dict(c)
                d["a"] = self.rng.random() * 6.28
                d["mark"] = False
                # mutação: cor muda um pouco, às vezes bastante
                if self.rng.random() < p.get("mut", 0.25):
                    d["c"] = np.clip(c["c"] + self.rng.normal(0, 38, 3), 40, 255)
                d["x"], d["y"] = c["x"] + 8, c["y"] + 8
                new.append(d)
        self.cells += new
        if die > 0 and len(self.cells) > 3:
            for c in list(self.cells):
                if self.rng.random() < die * dt and not c["mark"]:
                    self.cells.remove(c)
        if not any(c["mark"] for c in self.cells) and self.cells and p.get("mark", True):
            self.cells[0]["mark"] = True

    def frame(self, t, dur):
        k = self.prog(t, dur)
        while self.last < t:
            self.step(1 / FPS, k)
            self.last += 1 / FPS
        p = self.p
        sc = p.get("scroll", 14) * S
        img = crop_scroll(self.bg, t * sc, t * sc * 0.4).copy()
        cs = crop_scroll((self.caus * 255).astype(np.uint8), -t * 22 * S, t * 15 * S).astype(np.int32)
        cs2 = crop_scroll((self.caus * 255).astype(np.uint8), t * 12 * S + 300, -t * 18 * S).astype(np.int32)
        cau = (cs * cs2 // 255)[..., None]
        img = to_u8(img.astype(np.float32) + cau * p.get("caus", 0.5))
        if p.get("mode") == "vent":
            # brilho de fumarola embaixo
            yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
            glow = (np.clip(yy - 0.55, 0, 1) ** 1.6 * 2.0)[..., None] * np.array([255, 120, 30], np.float32) * 0.5
            img = to_u8(img + glow * (0.8 + 0.2 * np.sin(t * 2)))
        if p.get("chimney"):
            for ci, (fx, fh, fw) in enumerate(((0.2, 0.62, 0.07), (0.52, 0.8, 0.09), (0.82, 0.5, 0.06))):
                x, hh, ww = fx * W, fh * H * 0.8, fw * W
                top = H - hh
                pts = [(x - ww, H), (x - ww * 0.32, top), (x + ww * 0.32, top - 4 * S), (x + ww, H)]
                for gk in range(7):
                    blend_circle(img, x, top, ww * (0.5 + gk * 0.28), (255, 110, 30), 0.05 + 0.01 * np.sin(t * 2 + ci))
                blend_poly(img, pts, (22, 16, 18), 1.0)
                cv2.polylines(img, [np.array(pts, np.int32)], False, (70, 40, 30), max(1, int(2 * S)), cv2.LINE_AA)
                cv2.ellipse(img, (int(x), int(top)), (int(ww * 0.3), int(ww * 0.09)), 0, 0, 360, (255, 170, 60), -1, cv2.LINE_AA)
                for i in range(26):
                    ph = (t * 38 * S + i * 53 * S) % (330 * S)
                    sx = x + np.sin(ph * 0.02 + i) * (14 + ph * 0.12) * S
                    blend_circle(img, sx, top - ph, (6 + ph * 0.07) * S, (130, 118, 120), 0.34 * (1 - ph / (330 * S)))
        for (x, y, r, v) in self.bub:
            yy = (y - v * S * t) % H
            xx = x + np.sin(t * 1.3 + x) * 6 * S
            cv2.circle(img, (int(xx), int(yy)), max(1, int(r * S)), (255, 255, 255), 1, cv2.LINE_AA)
        mrk = None
        for c in self.cells:
            col = tuple(int(x) for x in c["c"])
            dark = tuple(int(x * 0.55) for x in c["c"])
            r = c["r"] * (1 + 0.04 * np.sin(t * 3 + c["ph"]))
            blend_circle(img, c["x"], c["y"], r + 3 * S, (255, 255, 255), 0.16)
            blend_circle(img, c["x"], c["y"], r, col, 0.78)
            cv2.circle(img, (int(c["x"]), int(c["y"])), int(r), dark, max(1, int(3 * S)), cv2.LINE_AA)
            cv2.circle(img, (int(c["x"] + r * 0.08), int(c["y"] + r * 0.05)), int(r * 0.32), dark, -1, cv2.LINE_AA)
            cv2.circle(img, (int(c["x"] - r * 0.35), int(c["y"] - r * 0.4)), max(1, int(r * 0.14)), (255, 255, 255), -1, cv2.LINE_AA)
            if c["mark"]:
                mrk = (c["x"], c["y"])
                cv2.circle(img, (int(c["x"]), int(c["y"])), int(r + 14 * S), (230, 30, 30), max(2, int(5 * S)), cv2.LINE_AA)
        if mrk:
            self.track["mark"] = mrk
        self.track["n"] = len(self.cells)
        return vignette(img, 0.35)


# ---------------------------------------------------------------- CRIATURAS
def draw_blind(img, x, y, ang, r, t, ph, land=False, claws=0.0):
    ca, sa = np.cos(ang), np.sin(ang)
    if land:
        blend_circle(img, x + r * 0.35, y + r * 0.45, r * 1.05, (10, 25, 10), 0.45)
    for side in (-1, 1):
        for i in range(3):
            o = (i - 1) * r * 0.5
            wig = np.sin(t * 6 + ph + i * 2) * r * 0.18
            bx, by = x + ca * o - sa * side * r * 0.5, y + sa * o + ca * side * r * 0.5
            ex, ey = bx - sa * side * (r * 0.75 + wig), by + ca * side * (r * 0.75 + wig)
            cv2.line(img, (int(bx), int(by)), (int(ex), int(ey)), (25, 40, 90) if not land else (35, 28, 28), max(1, int(r * 0.12)), cv2.LINE_AA)
    body = (62, 110, 205) if not land else (70, 58, 58)
    cv2.ellipse(img, (int(x), int(y)), (int(r), int(r * 0.7)), np.degrees(ang), 0, 360, body, -1, cv2.LINE_AA)
    cv2.ellipse(img, (int(x), int(y)), (int(r), int(r * 0.7)), np.degrees(ang), 0, 360, tuple(int(c * 0.55) for c in body), max(1, int(r * 0.1)), cv2.LINE_AA)
    cv2.ellipse(img, (int(x - ca * r * 0.1 - sa * r * 0.12), int(y - sa * r * 0.1 + ca * r * 0.12)), (int(r * 0.55), int(r * 0.3)), np.degrees(ang), 0, 360, tuple(min(255, int(c * 1.35)) for c in body), -1, cv2.LINE_AA)
    if claws > 0.05:
        for side in (-1, 1):
            hx, hy = x + ca * r * 0.95 - sa * side * r * 0.35, y + sa * r * 0.95 + ca * side * r * 0.35
            cv2.line(img, (int(hx), int(hy)), (int(hx + ca * r * 0.7 * claws), int(hy + sa * r * 0.7 * claws)), (230, 230, 240), max(2, int(r * 0.14)), cv2.LINE_AA)


def draw_torp(img, x, y, ang, r, t, ph, speed=1.0):
    ca, sa = np.cos(ang), np.sin(ang)
    pts = []
    for i in range(6):
        u = i / 5
        wag = np.sin(t * 9 * speed + ph - u * 3) * r * 0.22 * u
        pts.append((x - ca * u * r * 2.4 - sa * wag, y - sa * u * r * 2.4 + ca * wag))
    cv2.polylines(img, [np.array(pts, np.int32)], False, (205, 218, 232), max(2, int(r * 0.34)), cv2.LINE_AA)
    cv2.polylines(img, [np.array(pts[3:], np.int32)], False, (120, 150, 190), max(1, int(r * 0.2)), cv2.LINE_AA)
    cv2.circle(img, (int(x + ca * r * 0.2), int(y + sa * r * 0.2)), max(1, int(r * 0.12)), (10, 10, 20), -1, cv2.LINE_AA)


def draw_anc(img, x, y, r, t, ph):
    pul = 1 + 0.06 * np.sin(t * 2 + ph)
    blend_circle(img, x, y, r * pul * 1.25, (230, 200, 90), 0.35)
    cv2.circle(img, (int(x), int(y)), int(r * pul), (245, 205, 70), -1, cv2.LINE_AA)
    cv2.circle(img, (int(x), int(y)), int(r * pul * 0.62), (80, 130, 210), -1, cv2.LINE_AA)
    cv2.circle(img, (int(x), int(y)), int(r * pul * 0.25), (30, 50, 110), -1, cv2.LINE_AA)


def draw_mola(img, x, y, ang, r, t, ph, air=0.0):
    ca, sa = np.cos(ang), np.sin(ang)
    if air > 0:
        blend_circle(img, x + r * 0.5, y + r * 0.9, r, (0, 0, 0), 0.18)
        r = r * (1 + air * 0.35)
    for side in (-1, 1):
        for i in range(2):
            o = (i - 0.5) * r * 0.9
            ex = x + ca * o - sa * side * r * 1.0
            ey = y + sa * o + ca * side * r * 1.0
            cv2.line(img, (int(x + ca * o), int(y + sa * o)), (int(ex), int(ey)), (150, 60, 30), max(1, int(r * 0.16)), cv2.LINE_AA)
    cv2.ellipse(img, (int(x), int(y)), (int(r), int(r * 0.55)), np.degrees(ang), 0, 360, (240, 130, 60), -1, cv2.LINE_AA)
    tx, ty = x - ca * r * 1.0, y - sa * r * 1.0
    cv2.line(img, (int(x - ca * r * 0.7), int(y - sa * r * 0.7)), (int(tx - ca * r * 0.6), int(ty - sa * r * 0.6 + 0 * air)), (200, 90, 40), max(1, int(r * 0.2)), cv2.LINE_AA)
    cv2.circle(img, (int(x + ca * r * 0.55), int(y + sa * r * 0.55)), max(1, int(r * 0.13)), (20, 10, 10), -1, cv2.LINE_AA)


def draw_esp(img, x, y, r, t, ph, toxic=0.0, land=False, glow=0.0, six=True):
    n = 6 if six else 5
    pts = []
    for i in range(n * 2):
        a = t * 0.15 + ph + i * np.pi / n
        rr = r if i % 2 == 0 else r * (0.5 if not land else 0.62)
        pts.append((x + np.cos(a) * rr, y + np.sin(a) * rr))
    base = np.array((225, 120, 160), np.float32)
    vivid = np.array([(70, 110, 245), (150, 70, 220), (250, 140, 40), (250, 225, 60)][int(ph * 3) % 4], np.float32)
    col = tuple(int(c) for c in lerp(base, vivid, toxic))
    if land:
        blend_circle(img, x + r * 0.3, y + r * 0.4, r * 0.9, (10, 25, 10), 0.4)
    if glow > 0:
        blend_circle(img, x, y, r * 2.6, (80, 190, 255), 0.22 * glow)
        blend_circle(img, x, y, r * 1.6, (160, 230, 255), 0.35 * glow)
    blend_poly(img, pts, col, 1.0)
    cv2.polylines(img, [np.array(pts, np.int32)], True, tuple(int(c * 0.55) for c in col), max(1, int(r * 0.08)), cv2.LINE_AA)
    cv2.circle(img, (int(x), int(y)), max(2, int(r * 0.22)), tuple(min(255, int(c * 1.3)) for c in col), -1, cv2.LINE_AA)
    if glow > 0:
        for i in range(0, n * 2, 2):
            a = t * 0.15 + ph + i * np.pi / n
            cv2.circle(img, (int(x + np.cos(a) * r * 0.9), int(y + np.sin(a) * r * 0.9)), max(2, int(r * 0.13)), (210, 245, 255), -1, cv2.LINE_AA)


# ---------------------------------------------------------------- RECIFE / TERRA
class TopScene(Base):
    """Cena vista de cima. terrain: sea | grass | desert | snow | cave | night"""
    TERR = {
        "sea": [(0, (150, 140, 100)), (0.45, (205, 190, 140)), (0.8, (225, 212, 165)), (1, (170, 200, 180))],
        "grass": [(0, (35, 100, 40)), (0.5, (70, 150, 55)), (1, (140, 190, 70))],
        "desert": [(0, (190, 130, 60)), (0.5, (225, 170, 90)), (1, (240, 200, 130))],
        "snow": [(0, (190, 205, 225)), (0.6, (235, 242, 252)), (1, (255, 255, 255))],
        "night": [(0, (5, 12, 24)), (0.5, (10, 28, 40)), (1, (20, 52, 64))],
    }

    def __init__(self, p, seed=2):
        super().__init__(p, seed)
        ter = p.get("terrain", "sea")
        self.bg, _ = tex(seed, self.TERR[ter], 6, 3)
        self.ter = ter
        self.ents = []
        R = self.rng
        counts = p.get("groups", {})
        sz = p.get("size", 1.0) * S
        for kind, n in counts.items():
            for i in range(n):
                e = dict(kind=kind, x=R.random() * W, y=R.random() * H, a=R.random() * 6.28, ph=R.random() * 6.28,
                         r=(dict(blind=46, torp=15, anc=30, mola=15, esp=34)[kind]) * sz * (0.8 + R.random() * 0.4), hop=0.0, vx=0.0, vy=0.0, id=i)
                self.ents.append(e)
        # elementos estáticos (rochas/árvores)
        self.props = []
        nt = p.get("trees", 0)
        for i in range(nt):
            self.props.append((R.random() * W, R.random() * H, (60 + R.random() * 60) * S))
        self.rocks = [(R.random() * W, R.random() * H, (40 + R.random() * 70) * S) for _ in range(p.get("rocks", 7))]
        self.last = 0.0
        self.snow = [(R.random() * W, R.random() * H, R.random() * 40 + 40) for _ in range(p.get("flakes", 0))]
        self.flies = [(R.random() * W, R.random() * H, R.random() * 6.28) for _ in range(p.get("flies", 0))]

    def step(self, dt, t, k):
        p = self.p
        sp = p.get("speed", 1.0)
        torps = [e for e in self.ents if e["kind"] == "torp"]
        if torps:
            cx = np.mean([e["x"] for e in torps])
            cy = np.mean([e["y"] for e in torps])
        for e in self.ents:
            kd = e["kind"]
            if kd == "anc":
                continue
            if kd == "torp":
                tx = W * 0.5 + np.cos(t * 0.35 + e["id"] * 0.0) * W * 0.32
                ty = H * 0.5 + np.sin(t * 0.5) * H * 0.3
                dx, dy = tx - e["x"], ty - e["y"]
                ang = np.arctan2(dy, dx) + np.sin(t * 2 + e["ph"]) * 0.5
                e["a"] += np.arctan2(np.sin(ang - e["a"]), np.cos(ang - e["a"])) * min(1, dt * 2.0)
                v = 150 * S * sp
            elif kd == "mola":
                near = [q for q in torps if (q["x"] - e["x"]) ** 2 + (q["y"] - e["y"]) ** 2 < (170 * S) ** 2]
                if near and e["hop"] <= 0:
                    q = near[0]
                    e["a"] = np.arctan2(e["y"] - q["y"], e["x"] - q["x"])
                    e["hop"] = 0.45
                e["a"] += (self.rng.random() - 0.5) * 0.3
                v = (330 * S if e["hop"] > 0 else 18 * S) * sp
                e["hop"] -= dt
            elif kd == "blind":
                e["a"] += (self.rng.random() - 0.5) * 0.25
                v = 22 * S * sp
            else:  # esp
                e["a"] += (self.rng.random() - 0.5) * 0.2
                v = (14 if self.ter == "sea" else 26) * S * sp
            e["x"] = (e["x"] + np.cos(e["a"]) * v * dt) % W
            e["y"] = (e["y"] + np.sin(e["a"]) * v * dt) % H

    def frame(self, t, dur):
        k = self.prog(t, dur)
        while self.last < t:
            self.step(1 / FPS, self.last, k)
            self.last += 1 / FPS
        p = self.p
        sc = p.get("scroll", 10) * S
        img = crop_scroll(self.bg, t * sc, t * sc * 0.3).copy()
        ter = self.ter
        if ter == "sea":
            # água: tinta turquesa com cáusticas leves
            ph = np.sin(t * 0.8) * 0.5
            tide = self.interp(p.get("tide", 0.0), k)
            water = np.array([60, 160, 165], np.float32)
            a = 0.28 - 0.2 * tide
            img = to_u8(img * (1 - a) + water * a)
            for i, (x, y, r) in enumerate(self.rocks):
                blend_circle(img, x + 8 * S, y + 10 * S, r, (60, 55, 50), 0.35)
                blend_circle(img, x, y, r, (95, 88, 85), 1.0)
                blend_circle(img, x - r * 0.2, y - r * 0.25, r * 0.6, (125, 118, 112), 1.0)
        if ter in ("grass", "desert", "snow", "night"):
            for (x, y, r) in self.rocks:
                blend_circle(img, x + 6 * S, y + 8 * S, r * 0.6, (0, 0, 0), 0.3)
                blend_circle(img, x, y, r * 0.55, (110, 105, 100) if ter != "night" else (35, 55, 60), 1.0)
        # entidades por camada
        order = {"anc": 0, "esp": 1, "blind": 2, "mola": 3, "torp": 4}
        land = ter != "sea"
        for e in sorted(self.ents, key=lambda q: order[q["kind"]]):
            x, y, a, r, ph = e["x"], e["y"], e["a"], e["r"], e["ph"]
            kd = e["kind"]
            if kd == "anc":
                draw_anc(img, x, y, r, t, ph)
            elif kd == "esp":
                tox = self.interp(p.get("toxic", 0.0), k)
                draw_esp(img, x, y, r, t, ph, tox, land=land, glow=p.get("glow", 0.0) * (0.6 + 0.4 * np.sin(t * 3 + ph)))
            elif kd == "blind":
                draw_blind(img, x, y, a, r, t, ph, land=land, claws=self.interp(p.get("claws", 0.0), k))
            elif kd == "mola":
                draw_mola(img, x, y, a, r, t, ph, air=max(0.0, e["hop"] * 2))
            elif kd == "torp":
                draw_torp(img, x, y, a, r, t, ph)
        for (x, y, r) in self.props:
            blend_circle(img, x + r * 0.35, y + r * 0.45, r * 1.0, (0, 0, 0), 0.30)
            blend_circle(img, x, y, r * 0.22, (95, 70, 50), 1.0)
            for j in range(5):
                aa = j * 1.26 + t * 0.05
                cv2.ellipse(img, (int(x + np.cos(aa) * r * 0.6), int(y + np.sin(aa) * r * 0.6)), (int(r * 0.55), int(r * 0.16)), np.degrees(aa), 0, 360, (30, 120, 45), -1, cv2.LINE_AA)
        for (x, y, v) in self.snow:
            cv2.circle(img, (int((x + t * 20 + np.sin(t + v) * 10) % W), int((y + t * v * S) % H)), max(1, int(2.5 * S)), (255, 255, 255), -1, cv2.LINE_AA)
        for (x, y, a) in self.flies:
            fx = (x + np.sin(t * 0.7 + a) * 90 * S) % W
            fy = (y + np.cos(t * 0.5 + a * 2) * 70 * S) % H
            blend_circle(img, fx, fy, 9 * S, (200, 255, 160), 0.18)
            cv2.circle(img, (int(fx), int(fy)), max(1, int(2.5 * S)), (235, 255, 200), -1, cv2.LINE_AA)
        # rastreamento p/ etiquetas
        tr = p.get("track", {})
        for nm, (kd, idx) in tr.items():
            c = [e for e in self.ents if e["kind"] == kd]
            if c:
                self.track[nm] = (c[idx % len(c)]["x"], c[idx % len(c)]["y"])
        if ter == "night":
            img = to_u8(img * 0.9)
        if p.get("tint"):
            tt = np.array(p["tint"][:3], np.float32)
            img = to_u8(img * (1 - p["tint"][3]) + tt * p["tint"][3])
        return vignette(img, 0.4)


class FadeText(Base):
    """cartão de texto simples (título/final)"""

    def frame(self, t, dur):
        from . import hud
        img = np.zeros((H, W, 3), np.uint8)
        img[:] = (6, 8, 20)
        a = min(1, t / 0.8, (dur - t) / 0.8)
        for i, (s, size, col) in enumerate(self.p.get("lines", [])):
            hud.text(img, s, W / 2, H * 0.38 + i * 90 * S, size, tuple(col), anchor="c", alpha=max(0, a))
        return img


SCENES = {"planet": PlanetScene, "cells": CellScene, "top": TopScene, "card": FadeText}
