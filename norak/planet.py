"""Globo pixelado de Norak: textura procedural + iluminação + efeitos."""
import numpy as np
import cv2
from .core import *

# keyframes de era: ano (em bilhões) -> parâmetros do planeta
KEYS = {
    #            ano:  [lava, ocean, cloud, ice, veg, desert, purple, green, rust]
    0.000: [1.00, 0.00, 0.10, 0.00, 0.00, 0.0, 0.0, 0.0, 0.0],
    0.015: [0.60, 0.05, 0.45, 0.00, 0.00, 0.0, 0.0, 0.0, 0.0],
    0.060: [0.10, 0.45, 0.60, 0.00, 0.00, 0.0, 0.0, 0.0, 0.0],
    0.150: [0.00, 0.62, 0.50, 0.04, 0.00, 0.0, 0.0, 0.0, 0.0],
    0.900: [0.00, 0.62, 0.45, 0.04, 0.00, 0.0, 0.0, 0.0, 0.0],
    1.300: [0.00, 0.62, 0.45, 0.04, 0.00, 0.0, 0.8, 0.0, 0.0],
    1.800: [0.00, 0.62, 0.45, 0.04, 0.00, 0.0, 0.3, 0.8, 0.0],
    2.300: [0.00, 0.62, 0.50, 0.04, 0.00, 0.0, 0.0, 0.5, 0.9],
    2.900: [0.00, 0.62, 0.50, 0.04, 0.00, 0.0, 0.0, 0.0, 0.3],
    3.300: [0.00, 0.62, 0.55, 0.05, 0.00, 0.0, 0.0, 0.0, 0.0],
    4.000: [0.00, 0.60, 0.55, 0.05, 0.22, 0.0, 0.0, 0.0, 0.0],
    4.300: [0.00, 0.56, 0.55, 0.05, 0.75, 0.1, 0.0, 0.0, 0.0],
    4.700: [0.00, 0.50, 0.50, 0.05, 0.70, 0.55, 0.0, 0.0, 0.0],
    4.850: [0.00, 0.58, 0.70, 0.12, 0.50, 0.50, 0.0, 0.0, 0.0],
    5.000: [0.00, 0.58, 0.55, 0.85, 0.15, 0.30, 0.0, 0.0, 0.0],
    5.200: [0.00, 0.60, 0.50, 0.30, 0.40, 0.25, 0.0, 0.0, 0.0],
    5.500: [0.00, 0.62, 0.50, 0.14, 0.85, 0.20, 0.0, 0.0, 0.0],
}
NAMES = ["lava", "ocean", "cloud", "ice", "veg", "desert", "purple", "green", "rust"]


def era_params(year_gy):
    ks = sorted(KEYS)
    out = {}
    for i, n in enumerate(NAMES):
        out[n] = float(np.interp(year_gy, ks, [KEYS[k][i] for k in ks]))
    return out


class World:
    def __init__(self, seed=11, w=512, h=256):
        self.w, self.h = w, h
        self.r = rank01(sphere_fbm(h, w, seed, 6, 2))
        self.m = sphere_fbm(h, w, seed + 1, 4, 3)
        self.c = sphere_fbm(h, w, seed + 2, 5, 3)
        self.rid = 1 - np.abs(2 * sphere_fbm(h, w, seed + 3, 5, 3) - 1)
        self.j = sphere_fbm(h, w, seed + 4, 3, 4)
        lat = np.pi / 2 - (np.arange(h) + 0.5) / h * np.pi
        self.lat = np.repeat(lat[:, None], w, 1).astype(np.float32)
        self.alat = np.abs(self.lat) / (np.pi / 2)

    def colorize(self, p, t=0.0, ash=0.0):
        r, m, alat = self.r, self.m, self.alat
        ocean = max(p["ocean"], 0.0001)
        sea = r < ocean
        depth = clamp((ocean - r) / ocean)
        shallow = np.array([70, 190, 225], np.float32)
        deep = np.array([20, 70, 170], np.float32)
        col = lerp(shallow, deep, (depth ** 0.55)[..., None])
        # tons de mar por era
        for key, tint in (("purple", (120, 60, 170)), ("green", (40, 170, 110)), ("rust", (150, 60, 40))):
            col = lerp(col, np.array(tint, np.float32), clamp(p[key] * 0.85))
        # terra
        e = clamp((r - ocean) / (1 - ocean + 1e-6))
        rock = lerp(np.array([70, 62, 62], np.float32), np.array([125, 112, 105], np.float32), e[..., None])
        veg = p["veg"] * smoothstep(0.18, 0.40, m * (1.15 - 0.45 * alat) + 0.1 * (1 - e))
        green = lerp(np.array([25, 135, 55], np.float32), np.array([110, 175, 65], np.float32), clamp(e * 1.5)[..., None])
        land = lerp(rock, green, veg[..., None])
        dry = p["desert"] * smoothstep(0.38, 0.6, 1 - m + 0.25 * (1 - alat) - 0.2 * e)
        land = lerp(land, np.array([218, 158, 70], np.float32), clamp(dry)[..., None] * (1 - 0.6 * veg[..., None]))
        mount = smoothstep(0.82, 0.97, e)
        land = lerp(land, np.array([205, 205, 210], np.float32), mount[..., None])
        # purpura de terras (ferro/microbios na costa)
        col = np.where(sea[..., None], col, land)
        # lava
        lava = p["lava"]
        emis = np.zeros_like(col)
        if lava > 0.01:
            crust = np.array([34, 26, 28], np.float32)
            col = lerp(col, crust, clamp(lava * 1.4)[..., None] if hasattr(lava, "shape") else min(lava * 1.4, 1))
            crack = smoothstep(0.80, 0.93, self.rid) * lava
            glow = smoothstep(0.55, 0.98, self.rid) * lava * 0.55 + crack
            emis = glow[..., None] * np.array([255, 120, 20], np.float32)
        # gelo
        ice = p["ice"]
        if ice > 0.005:
            line = 1.0 - ice * 0.95
            im = smoothstep(line - 0.06, line + 0.06, alat + (self.j - 0.5) * 0.28)
            col = lerp(col, np.array([236, 244, 255], np.float32), im[..., None])
        # nuvens
        c = np.roll(self.c, int(t * 3) % self.w, axis=1)
        cm = smoothstep(1 - p["cloud"] * 0.75 - 0.08, 1 - p["cloud"] * 0.75 + 0.12, c)
        cc = lerp(np.array([245, 245, 252], np.float32), np.array([205, 185, 230], np.float32), (self.j * 0.9)[..., None])
        if ash > 0:
            cc = lerp(cc, np.array([90, 70, 65], np.float32), ash)
            cm = clamp(cm + ash * 0.7 * smoothstep(0.35, 0.6, c))
        col = lerp(col, cc, (cm * 0.92)[..., None])
        return col, emis, sea & (cm < 0.3)


class Globe:
    def __init__(self, world, scale=4, seed=3):
        self.world = world
        self.sc = scale
        self.gw, self.gh = W // scale, H // scale
        rng = np.random.default_rng(seed)
        st = np.zeros((self.gh, self.gw), np.float32)
        n = int(self.gw * self.gh * 0.0035)
        st[rng.integers(0, self.gh, n), rng.integers(0, self.gw, n)] = rng.random(n) * 0.8 + 0.2
        self.stars = st
        self.yy, self.xx = np.mgrid[0:self.gh, 0:self.gw].astype(np.float32)

    def project(self, lon, lat, rot, tilt, cx, cy, R):
        """lon/lat do mundo -> pixel na tela (ou None se estiver atrás)."""
        x = np.cos(lat) * np.cos(lon + rot)
        y = np.sin(lat)
        z = np.cos(lat) * np.sin(lon + rot)
        # gira pelo tilt em X
        ct, st = np.cos(tilt), np.sin(tilt)
        y2 = y * ct - z * st
        z2 = y * st + z * ct
        if z2 <= 0:
            return None
        return cx + x * R, cy - y2 * R

    def render(self, t, p, rot, tilt=0.38, zoom=0.82, cx=0.5, cy=0.5, ash=0.0, impact=None, moons=True, sun=(-0.62, 0.30, 0.72)):
        gw, gh = self.gw, self.gh
        R = zoom * gh / 2
        pcx, pcy = gw * cx, gh * cy
        u = (self.xx - pcx) / R
        v = -(self.yy - pcy) / R
        d2 = u * u + v * v
        mask = d2 <= 1.0
        nz = np.sqrt(np.clip(1 - d2, 0, 1))
        # normal de visão -> mundo
        ct, st = np.cos(tilt), np.sin(tilt)
        y1 = v * ct + nz * st
        z1 = -v * st + nz * ct
        x1 = u
        cr, sr = np.cos(rot), np.sin(rot)
        xw = x1 * cr + z1 * sr
        zw = -x1 * sr + z1 * cr
        lon = np.arctan2(zw, xw)
        lat = np.arcsin(np.clip(y1, -1, 1))
        col, emis, spec_m = self.world.colorize(p, t, ash)
        tw, th = self.world.w, self.world.h
        tx = ((lon / (2 * np.pi) + 0.5) * tw).astype(np.int32) % tw
        ty = np.clip(((0.5 - lat / np.pi) * th).astype(np.int32), 0, th - 1)
        base = col[ty, tx]
        em = emis[ty, tx]
        L = np.array(sun, np.float32)
        L /= np.linalg.norm(L)
        diff = np.clip(u * L[0] + v * L[1] + nz * L[2], 0, 1)
        shade = 0.07 + 1.05 * diff ** 0.85
        lit = base * shade[..., None] + em
        hv = L + np.array([0, 0, 1], np.float32)
        hv /= np.linalg.norm(hv)
        spec = np.clip(u * hv[0] + v * hv[1] + nz * hv[2], 0, 1) ** 60
        lit += (spec * spec_m[ty, tx] * 55)[..., None] * np.array([1, 1, 1], np.float32)
        rim = (1 - nz) ** 3.0
        atm = np.array([90, 150, 255], np.float32) * (0.25 + 0.9 * diff)[..., None] * rim[..., None] * (1.4 - 1.1 * p["lava"])
        if p["lava"] > 0.3:
            atm = np.array([255, 110, 40], np.float32) * rim[..., None] * 0.6
        lit += atm
        # fundo + brilho em volta
        d = np.sqrt(d2)
        bg = np.repeat(self.stars[..., None], 3, 2) * np.array([230, 235, 255], np.float32)
        bg += np.array([5, 6, 18], np.float32)
        halo = np.exp(-np.clip(d - 1, 0, None) * 14.0) * (d > 1) * 0.55
        halo_col = np.array([255, 110, 40], np.float32) if p["lava"] > 0.3 else np.array([70, 120, 230], np.float32)
        bg += halo[..., None] * halo_col * (0.35 + 0.65 * np.clip(u * L[0] * -0.5 + 0.6, 0, 1))[..., None]
        img = np.where(mask[..., None], lit, bg)
        out = to_u8(img)
        if moons:
            self._moons(out, t, pcx, pcy, R, nz_mask=mask)
        if impact is not None:
            self._impact(out, impact, rot, tilt, pcx, pcy, R)
        return cv2.resize(out, (W, H), interpolation=cv2.INTER_NEAREST)

    def _moons(self, out, t, cx, cy, R, nz_mask):
        for k, (orb, size, sp, ph, col) in enumerate(((1.65, 0.10, 0.20, 0.5, (150, 150, 158)), (2.2, 0.06, -0.13, 2.4, (190, 170, 150)))):
            a = t * sp + ph
            mx = cx + np.cos(a) * orb * R
            my = cy + np.sin(a) * orb * R * 0.22 - 0.1 * R
            behind = np.sin(a) < 0 and abs(mx - cx) < R and abs(my - cy) < R
            if behind and ((mx - cx) ** 2 + (my - cy) ** 2) < R * R:
                continue
            r = max(2, int(size * R))
            cv2.circle(out, (int(mx), int(my)), r, col, -1)
            cv2.circle(out, (int(mx + r * 0.35), int(my + r * 0.2)), int(r * 0.95), tuple(int(c * 0.35) for c in col), -1)
            cv2.circle(out, (int(mx - r * 0.2), int(my - r * 0.2)), max(1, r // 4), tuple(int(c * 0.7) for c in col), -1)

    def _impact(self, out, imp, rot, tilt, cx, cy, R):
        ts, lon, lat = imp["t"], imp["lon"], imp["lat"]
        if ts < 0:
            # asteroide chegando
            f = clamp(1 + ts / 1.8)
            sx, sy = cx + R * 2.4 - f * R * 1.6, cy - R * 1.4 + f * R * 1.0
            cv2.line(out, (int(sx + 40), int(sy - 28)), (int(sx), int(sy)), (255, 190, 90), 2)
            cv2.circle(out, (int(sx), int(sy)), 3, (255, 240, 200), -1)
            return
        pt = self.project(lon, lat, rot, tilt, cx, cy, R)
        if pt is None:
            return
        px, py = pt
        flash = np.exp(-ts * 1.5)
        r = int(R * (0.04 + 0.35 * (1 - np.exp(-ts * 0.7))))
        ov = out.copy()
        cv2.circle(ov, (int(px), int(py)), max(2, int(R * 0.18 * flash + 3)), (255, 235, 170), -1)
        cv2.circle(ov, (int(px), int(py)), r, (255, 130, 40), max(1, int(R * 0.03 * flash + 1)))
        cv2.addWeighted(ov, 0.85, out, 0.15, 0, out)
