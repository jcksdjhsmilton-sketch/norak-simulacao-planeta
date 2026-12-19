"""HUD estilo simulador: caixas amarelas, placar, etiquetas, roleta."""
import os
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
from .core import *

_FONTS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]
_FONT = next((f for f in _FONTS if os.path.exists(f)), None)
_cache = {}
YEL = (255, 226, 110)
WHITE = (240, 240, 240)


def _font(size):
    return ImageFont.truetype(_FONT, size) if _FONT else ImageFont.load_default()


def sprite(text, size, color):
    key = (text, size, color)
    if key in _cache:
        return _cache[key]
    f = _font(size)
    box = f.getbbox(text)
    w, h = box[2] + 6, box[3] + 8
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((3, 3), text, font=f, fill=color + (255,), stroke_width=max(1, size // 14), stroke_fill=(0, 0, 0, 255))
    a = np.asarray(im)
    _cache[key] = a
    return a


def text(img, s, x, y, size=26, color=YEL, anchor="l", alpha=1.0):
    size = max(8, int(size * S))
    sp = sprite(s, size, color)
    h, w = sp.shape[:2]
    if anchor == "c":
        x -= w // 2
    elif anchor == "r":
        x -= w
    x, y = int(x), int(y)
    x0, y0 = max(x, 0), max(y, 0)
    x1, y1 = min(x + w, img.shape[1]), min(y + h, img.shape[0])
    if x0 >= x1 or y0 >= y1:
        return w, h
    s_ = sp[y0 - y:y1 - y, x0 - x:x1 - x]
    a = (s_[..., 3:4].astype(np.float32) / 255.0) * alpha
    roi = img[y0:y1, x0:x1]
    roi[:] = to_u8(roi * (1 - a) + s_[..., :3] * a)
    return w, h


def panel(img, x, y, w, h, border=YEL, alpha=0.55):
    x, y, w, h = int(x), int(y), int(w), int(h)
    roi = img[y:y + h, x:x + w]
    if roi.size == 0:
        return
    roi[:] = to_u8(roi * (1 - alpha) + np.array([8, 8, 20], np.float32) * alpha)
    cv2.rectangle(img, (x, y), (x + w, y + h), border, max(1, int(2 * S)))


def fmt_year(gy):
    """ano em bilhões -> texto"""
    if gy >= 1.0:
        return f"ANO {gy:.1f} BILHÕES".replace(".", ",")
    return f"ANO {int(round(gy * 1000))} MILHÕES"


def year_box(img, gy, extra=None):
    m = int(30 * S)
    lines = ["NORAK", fmt_year(gy)] + ([extra] if extra else [])
    w = int(330 * S) if len(lines[1]) < 20 else int(400 * S)
    panel(img, m, m, w, int((48 + 34 * (len(lines) - 1)) * S))
    text(img, lines[0], m + 14 * S, m + 6 * S, 22, (170, 160, 90))
    for i, l in enumerate(lines[1:]):
        text(img, l, m + 14 * S, m + (40 + 34 * i) * S, 26)


def speed_box(img, v):
    m = int(30 * S)
    s = f"VELOCIDADE ×{v:,}".replace(",", " ")
    w = int((len(s) * 17 + 28) * S)
    panel(img, W - m - w, m, w, int(48 * S))
    text(img, s, W - m - w + 14 * S, m + 10 * S, 24)


def score_box(img, rows, title=None, x=None, y=None):
    """rows: lista de (nome, valor, cor)"""
    m = int(30 * S)
    w = int(330 * S)
    h = int((20 + 36 * len(rows) + (34 if title else 0)) * S)
    x = W - m - w if x is None else x
    y = m + int(70 * S) if y is None else y
    panel(img, x, y, w, h)
    yy = y + 12 * S
    if title:
        text(img, title, x + 14 * S, yy, 20, (170, 160, 90))
        yy += 34 * S
    for name, val, col in rows:
        cv2.rectangle(img, (int(x + 14 * S), int(yy + 8 * S)), (int(x + 30 * S), int(yy + 24 * S)), col, -1)
        text(img, name, x + 40 * S, yy, 24, WHITE)
        text(img, str(val), x + w - 14 * S, yy, 24, YEL, anchor="r")
        yy += 36 * S


def tag(img, x, y, label, color=(255, 220, 60), ring=None, ring_r=60):
    if ring:
        cv2.circle(img, (int(x), int(y)), int(ring_r * S), (230, 30, 30), max(2, int(5 * S)), cv2.LINE_AA)
    sp = sprite(label, max(8, int(20 * S)), (20, 20, 20))
    h, w = sp.shape[:2]
    bx, by = int(x - w / 2 - 8 * S), int(y - (ring_r + 44) * S if ring else y - 70 * S)
    cv2.rectangle(img, (bx, by), (int(bx + w + 16 * S), int(by + h + 8 * S)), color, -1)
    text(img, label, bx + 8 * S, by + 2 * S, 20, (20, 20, 20))


def rules_box(img, items, shown=99):
    m = int(30 * S)
    w = int(330 * S)
    h = int((70 + 34 * len(items)) * S)
    x = W - m - w
    y = m + int(70 * S)
    panel(img, x, y, w, h)
    text(img, "REGRAS", x + 14 * S, y + 10 * S, 22, (170, 160, 90))
    for i, it in enumerate(items):
        if i < shown:
            text(img, f"[x] {it}", x + 14 * S, y + (46 + 34 * i) * S, 22, WHITE)


WHEEL = [("ASTEROIDE", (230, 90, 60)), ("SUPERVULCÃO", (240, 150, 40)), ("GLACIAÇÃO", (90, 170, 235)),
         ("SECA", (210, 190, 90)), ("MARÉ NEGRA", (110, 80, 170)), ("RAIO CÓSMICO", (80, 200, 140))]


def roulette(img, t, target, spin_dur=4.2, uses_left=3, pressed=False, cx=None, cy=None, r=None):
    """Roleta da catástrofe. t = segundos desde que apertou (ou <0 = parada)."""
    cx = int(W - 250 * S) if cx is None else cx
    cy = int(H * 0.5) if cy is None else cy
    r = int(170 * S) if r is None else r
    panel(img, cx - r - 36 * S, cy - r - 84 * S, 2 * r + 72 * S, 2 * r + 240 * S)
    text(img, "ROLETA DA CATÁSTROFE", cx, cy - r - 66 * S, 21, YEL, anchor="c")
    n = len(WHEEL)
    seg = 360 / n
    final = -(target * seg + seg / 2) + 90 * 0  # setor 'target' fica sob o ponteiro (topo)
    if pressed:
        k = ease(t / spin_dur)
        ang = final - 360 * 5 * (1 - k)
    else:
        ang = final + 0
    for i, (nm, col) in enumerate(WHEEL):
        a0 = ang + i * seg - 90
        cv2.ellipse(img, (cx, cy), (r, r), 0, a0, a0 + seg, col, -1, cv2.LINE_AA)
        cv2.ellipse(img, (cx, cy), (r, r), 0, a0, a0 + seg, (15, 15, 25), max(1, int(3 * S)), cv2.LINE_AA)
        am = np.deg2rad(a0 + seg / 2)
        cv2.circle(img, (int(cx + np.cos(am) * r * 0.72), int(cy + np.sin(am) * r * 0.72)), int(9 * S), (250, 250, 250), -1, cv2.LINE_AA)
    cv2.circle(img, (cx, cy), int(26 * S), (20, 20, 30), -1, cv2.LINE_AA)
    pt = np.array([[cx, cy - r - 6 * S], [cx - 16 * S, cy - r - 34 * S], [cx + 16 * S, cy - r - 34 * S]], np.int32)
    cv2.fillPoly(img, [pt], (255, 60, 60), cv2.LINE_AA)
    done = (not pressed) or t >= spin_dur
    lab = WHEEL[target][0] if done and pressed else "?"
    text(img, lab, cx, cy + r + 26 * S, 30, WHITE if lab != "?" else YEL, anchor="c")
    by = cy + r + 86 * S
    down = pressed and t < 0.25
    cv2.circle(img, (cx, int(by + (4 if down else 0) * S)), int(40 * S), (150, 20, 20), -1, cv2.LINE_AA)
    cv2.circle(img, (cx, int(by - (0 if down else 5 * S))), int(36 * S), (235, 45, 45), -1, cv2.LINE_AA)
    text(img, f"USOS RESTANTES: {uses_left}", cx, by + 52 * S, 18, (180, 170, 100), anchor="c")


def chapter_card(img, title, t, dur=3.2):
    if t > dur:
        return
    a = min(1, t / 0.4, (dur - t) / 0.5)
    sp = sprite(title.upper(), max(8, int(40 * S)), WHITE)
    h, w = sp.shape[:2]
    x = int(60 * S)
    y = int(H - 230 * S)
    roi = img[y - 14:y + h + 14, x - 20:x + w + 40]
    roi[:] = to_u8(roi * (1 - 0.55 * a) + 0)
    cv2.rectangle(img, (x - 20, y - 14), (x - 12, y + h + 14), YEL, -1)
    text(img, title.upper(), x, y, 40, WHITE, alpha=a)
