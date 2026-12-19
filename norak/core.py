"""Utilidades base: resolução, ruído, cores, easing."""
import os
import numpy as np
import cv2
from scipy.ndimage import map_coordinates

W = int(os.environ.get("NORAK_W", 1920))
H = int(os.environ.get("NORAK_H", 1080))
FPS = int(os.environ.get("NORAK_FPS", 30))
S = H / 1080.0  # fator de escala para tamanhos de UI


def clamp(x, a=0.0, b=1.0):
    return np.minimum(np.maximum(x, a), b)


def smoothstep(a, b, x):
    t = clamp((x - a) / (b - a))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def ease(t):
    t = float(clamp(t))
    return t * t * (3 - 2 * t)


def fbm2(h, w, seed, octaves=5, base=4):
    """Ruído fractal 2D que se repete nas bordas (tileable), 0..1."""
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        n = base * 2 ** o
        g = rng.random((n, n), dtype=np.float32)
        g = np.tile(g, (3, 3))
        big = cv2.resize(g, (3 * w, 3 * h), interpolation=cv2.INTER_CUBIC)
        out += amp * big[h:2 * h, w:2 * w]
        tot += amp
        amp *= 0.5
    out /= tot
    out = (out - out.min()) / (out.max() - out.min() + 1e-9)
    return out.astype(np.float32)


def sphere_fbm(h, w, seed, octaves=6, base=2):
    """Ruído fractal contínuo sobre uma esfera (textura equiretangular)."""
    lon = (np.arange(w) + 0.5) / w * 2 * np.pi - np.pi
    lat = np.pi / 2 - (np.arange(h) + 0.5) / h * np.pi
    LON, LAT = np.meshgrid(lon, lat)
    x = np.cos(LAT) * np.cos(LON)
    y = np.sin(LAT)
    z = np.cos(LAT) * np.sin(LON)
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        f = base * 2 ** o
        n = f * 2 + 4
        g = rng.random((n, n, n), dtype=np.float32)
        cx = (x + 1) / 2 * (n - 3) + 1
        cy = (y + 1) / 2 * (n - 3) + 1
        cz = (z + 1) / 2 * (n - 3) + 1
        out += amp * map_coordinates(g, [cx, cy, cz], order=1).astype(np.float32)
        tot += amp
        amp *= 0.5
    out /= tot
    out = cv2.GaussianBlur(out, (3, 3), 0)
    out = (out - out.min()) / (out.max() - out.min() + 1e-9)
    return out


def rank01(a):
    flat = a.ravel()
    r = np.empty_like(flat)
    r[np.argsort(flat)] = np.linspace(0, 1, flat.size, dtype=np.float32)
    return r.reshape(a.shape)


def blend_circle(img, cx, cy, r, color, alpha=1.0):
    """Círculo com transparência, só mexe na região necessária."""
    h, w = img.shape[:2]
    x0, x1 = int(max(cx - r - 2, 0)), int(min(cx + r + 3, w))
    y0, y1 = int(max(cy - r - 2, 0)), int(min(cy + r + 3, h))
    if x0 >= x1 or y0 >= y1:
        return
    roi = img[y0:y1, x0:x1]
    if alpha >= 0.99:
        cv2.circle(roi, (int(cx - x0), int(cy - y0)), int(r), color, -1, cv2.LINE_AA)
        return
    layer = roi.copy()
    cv2.circle(layer, (int(cx - x0), int(cy - y0)), int(r), color, -1, cv2.LINE_AA)
    cv2.addWeighted(layer, alpha, roi, 1 - alpha, 0, roi)


def blend_poly(img, pts, color, alpha=1.0):
    pts = np.asarray(pts, np.int32)
    x0, y0 = pts.min(0) - 2
    x1, y1 = pts.max(0) + 3
    h, w = img.shape[:2]
    x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, w), min(y1, h)
    if x0 >= x1 or y0 >= y1:
        return
    roi = img[y0:y1, x0:x1]
    layer = roi.copy() if alpha < 0.99 else roi
    cv2.fillPoly(layer, [pts - [x0, y0]], color, cv2.LINE_AA)
    if alpha < 0.99:
        cv2.addWeighted(layer, alpha, roi, 1 - alpha, 0, roi)


def to_u8(f):
    return np.clip(f, 0, 255).astype(np.uint8)


def vignette(img, strength=0.35):
    h, w = img.shape[:2]
    if not hasattr(vignette, "_m") or vignette._m.shape[:2] != (h, w):
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        d = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
        vignette._m = (1 - np.clip(d - 0.55, 0, 1) ** 1.6 * 1.0)[..., None].astype(np.float32)
    m = lerp(1.0, vignette._m, strength / 0.35 * 0.35)
    return to_u8(img * m)
