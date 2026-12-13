#!/usr/bin/env python3
"""Animierte Sumatra-Karte: je Station eine wiederverwendbare Folge
  a) Routenlinie zeichnet sich entlang der GPX-Strecke bis zum Ort (Kamera folgt),
  b) Pin poppt auf und leuchtet, Ortsname im Kasten,
  c) gerahmtes Foto-Kärtchen erscheint über dem Ort – es liegt fest auf der Karte,
  d) die Kamera fliegt in die Stadt und auf das Foto zu, bis es das Bild füllt  -> <id>_in.mp4 (letztes Bild = Foto)
     und am Kapitelende wieder zurück auf die Karte                              -> <id>_out.mp4 (erstes Bild = Foto).
Die Szene liegt im Schnitt zwischen _in und _out. Die Karte lebt: leichte Wellen auf dem Meer, kleine Palmen im Tiefland
(wiegen sich), Gipfelzeichen, Wahrzeichen an den Orten. Alles außer dem Kartenbild wird im Bildraum gezeichnet (scharf bei jedem Zoom).
Aufruf: python3 -I scripts/karte_anim.py <karte.json> <topo.png> <stops.json> <out_ordner> [--nur id,id] [--vorschau]
Voraussetzung: opencv, numpy, Pillow, ffmpeg. Schrift: assets/fonts/BarlowCondensed-Bold.ttf (OFL)."""
import argparse, json, math, subprocess, sys
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

a = argparse.ArgumentParser(); a.add_argument("karte_json"); a.add_argument("karte_png"); a.add_argument("stops"); a.add_argument("out")
a.add_argument("--nur"); a.add_argument("--vorschau", action="store_true", help="960x540, schneller")
a.add_argument("--font", default=str(Path(__file__).resolve().parent.parent / "assets/fonts/BarlowCondensed-Bold.ttf"))
o = a.parse_args()
K = json.loads(Path(o.karte_json).read_text(encoding="utf-8")); C = json.loads(Path(o.stops).read_text(encoding="utf-8"))
MAP = cv2.imread(o.karte_png)
if MAP is None: sys.exit(f"Karte nicht lesbar: {o.karte_png}")
MW, MH = K["size"]
if (MAP.shape[1], MAP.shape[0]) != (MW, MH): MAP = cv2.resize(MAP, (MW, MH), interpolation=cv2.INTER_LANCZOS4)
FPS = C["fps"]; W, H = C["groesse"]; Q = 0.5 if o.vorschau else 1.0
OW, OH = int(W * Q), int(H * Q); U = OW / 1920  # U = Einheit für Strichstärken
R = np.array(K["route"], np.float32); RXY, RKM = R[:, :2], R[:, 2]
WP = {w["name"]: w for w in K["wegpunkte"]}
PALM = np.array(K.get("palmen", []), np.float32).reshape(-1, 4); WELLE = np.array(K.get("wellen", []), np.float32).reshape(-1, 3)
GIPFEL = np.array([[g["x"], g["y"]] for g in K.get("gipfel", [])], np.float32).reshape(-1, 2)
out = Path(o.out); out.mkdir(parents=True, exist_ok=True)
INK, LINE, CREAM, GLOW = (30, 26, 24), (44, 62, 226), (224, 240, 247), (90, 200, 255)  # BGR

ease = lambda t: t * t * (3 - 2 * t)
def back(t, s=1.9): t -= 1; return 1 + t * t * ((s + 1) * t + s)
clamp = lambda v, a_=0.0, b=1.0: max(a_, min(b, v))
def P16(pts): return np.round(np.asarray(pts, np.float32) * 16).astype(np.int32)

def pos_at(km):
    i = int(np.searchsorted(RKM, km)); i = max(1, min(len(RKM) - 1, i))
    f = (km - RKM[i - 1]) / max(1e-6, RKM[i] - RKM[i - 1]); return RXY[i - 1] + (RXY[i] - RXY[i - 1]) * clamp(f), i

class Cam:
    """Sicht auf die Karte: Mittelpunkt (Kartenpixel) und Breite des Ausschnitts in Kartenpixeln."""
    def __init__(s, cx, cy, vw): s.cx, s.cy, s.vw = float(cx), float(cy), float(vw)
    def fix(s):
        s.vw = min(s.vw, MW); vh = s.vw * OH / OW
        s.cx = clamp(s.cx, s.vw / 2, MW - s.vw / 2); s.cy = clamp(s.cy, vh / 2, MH - vh / 2); return s
    @property
    def k(s): return OW / s.vw
    def M(s): return np.array([[s.k, 0, OW / 2 - s.cx * s.k], [0, s.k, OH / 2 - s.cy * s.k]], np.float32)
    def scr(s, p): return (np.asarray(p, np.float32) - (s.cx, s.cy)) * s.k + (OW / 2, OH / 2)
def mix(a_, b, t): return Cam(a_.cx + (b.cx - a_.cx) * t, a_.cy + (b.cy - a_.cy) * t, math.exp(math.log(a_.vw) + (math.log(b.vw) - math.log(a_.vw)) * t)).fix()
def fly(a_, b, t):
    """Zoomflug von a auf b: das Ziel wandert gleichmäßig in die Bildmitte (kein Wegdriften beim Hineinzoomen)."""
    vw = math.exp(math.log(a_.vw) + (math.log(b.vw) - math.log(a_.vw)) * t); r = (vw - b.vw) / (a_.vw - b.vw) if a_.vw != b.vw else 1 - t
    return Cam(b.cx + (a_.cx - b.cx) * r, b.cy + (a_.cy - b.cy) * r, vw)

def poly(img, pts, col, th, closed=False):
    if len(pts) > 1: cv2.polylines(img, [P16(pts)], closed, col, max(1, int(round(th))), cv2.LINE_AA, 4)
def vis(scr, m): return (scr[:, 0] > -m) & (scr[:, 0] < OW + m) & (scr[:, 1] > -m) & (scr[:, 1] < OH + m)

# --- lebendige Karte -------------------------------------------------------------------------------------
def draw_waves(img, cam, t):
    """Leichte Wellen: kurze helle Bögen auf dem Meer, die langsam atmen und treiben."""
    k = cam.k
    if not len(WELLE) or k > 6: return
    s = cam.scr(WELLE[:, :2]); ok = vis(s, 20 * k); m = np.zeros((OH, OW), np.uint8)
    shape = np.array([[-7, 0.5], [-3.5, -1.6], [0, 0.5], [3.5, -1.6], [7, 0.5]], np.float32) * k
    for (x, y), ph in zip(s[ok], WELLE[ok, 2]):
        al = 0.5 + 0.5 * math.sin(t * 0.9 + ph)
        if al < 0.08: continue
        cv2.polylines(m, [P16(shape + (x + math.sin(t * 0.45 + ph) * 4 * k, y))], False, int(46 * al), max(1, int(round(1.3 * k))), cv2.LINE_AA, 4)
    cv2.add(img, cv2.merge([m, m, m]), dst=img)

PALM_ANG = np.radians([-165, -128, -90, -52, -15])
def draw_palms(img, cam, t):
    """Kleine Palmen im Tiefland; Wedel wiegen sich leicht."""
    k = cam.k
    if not len(PALM) or k > 6: return
    s = cam.scr(PALM[:, :2]); ok = vis(s, 30 * k)
    for (x, y), ph, sc in zip(s[ok], PALM[ok, 2], PALM[ok, 3]):
        h = 13 * k * sc; sw = math.sin(t * 1.5 + ph) * 0.14; top = (x + h * 0.14 + sw * h * 0.25, y - h)
        poly(img, [(x, y), (x + h * 0.05, y - h * 0.5), top], (52, 78, 104), h * 0.11)
        for a_ in (PALM_ANG if h > 9 else PALM_ANG[::2]):
            a_ = a_ + sw; e = (top[0] + math.cos(a_) * h * 0.5, top[1] + math.sin(a_) * h * 0.5 + h * 0.06)
            poly(img, [top, ((top[0] + e[0]) / 2, (top[1] + e[1]) / 2 - h * 0.1), (e[0], e[1] + h * 0.14)], (58, 122, 62), h * 0.1)

def draw_peaks(img, cam):
    k = cam.k
    if not len(GIPFEL) or k > 6: return
    for x, y in cam.scr(GIPFEL):
        r = max(5.0, 6.5 * k) * U ** 0.5; tri = [(x - r, y + r * 0.7), (x + r, y + r * 0.7), (x, y - r)]
        cv2.fillPoly(img, [P16(tri)], (150, 168, 176), cv2.LINE_AA, 4); poly(img, tri, INK, max(1, r * 0.22), True)
        poly(img, [(x - r * 0.35, y - r * 0.25), (x, y + r * 0.1), (x + r * 0.3, y - r * 0.3)], CREAM, max(1, r * 0.18))

def rect(img, x0, y0, x1, y1, fill, lw):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; cv2.fillPoly(img, [P16(pts)], fill, cv2.LINE_AA, 4); poly(img, pts, INK, lw, True)
def ell(img, cx, cy, ax, ay, ang, fill, lw):
    c = tuple(P16((cx, cy))); axes = (max(1, int(ax * 16)), max(1, int(ay * 16)))
    cv2.ellipse(img, c, axes, ang, 0, 360, fill, -1, cv2.LINE_AA, 4); cv2.ellipse(img, c, axes, ang, 0, 360, INK, max(1, int(round(lw))), cv2.LINE_AA, 4)
def dome(img, cx, cy, r, lw):
    cv2.circle(img, tuple(P16((cx, cy))), int(r * 16), (36, 32, 30), -1, cv2.LINE_AA, 4); poly(img, [(cx, cy - r), (cx, cy - r * 1.7)], INK, lw)
def draw_landmark(img, kind, c, w):
    """Wahrzeichen als kleine Zeichnung. c = Fußpunkt Mitte (Bildraum), w = Breite in Pixeln."""
    x, y = c; lw = max(1.0, w * 0.03); WH = (236, 240, 244)
    if kind == "moschee":   # weißes Haus, schwarze Zwiebelkuppeln, zwei Minarette
        for sgn in (-1, 1):
            mx = x + sgn * w * 0.58; rect(img, mx - w * 0.035, y - w * 0.62, mx + w * 0.035, y, WH, lw); dome(img, mx, y - w * 0.64, w * 0.05, lw)
        rect(img, x - w * 0.5, y - w * 0.26, x + w * 0.5, y, WH, lw)
        for sgn in (-1, 1): dome(img, x + sgn * w * 0.33, y - w * 0.30, w * 0.095, lw)
        rect(img, x - w * 0.19, y - w * 0.40, x + w * 0.19, y, WH, lw); dome(img, x, y - w * 0.47, w * 0.165, lw)
        for dx in (-0.36, -0.1, 0.1, 0.36): rect(img, x + (dx - 0.035) * w, y - w * 0.15, x + (dx + 0.035) * w, y, (60, 56, 52), lw * 0.5)
    elif kind == "moschee_medan":   # Große Moschee Medan: achteckiger Bau, große schwarze Kuppel, vier kleine, ein Minarett
        mx = x + w * 0.74; rect(img, mx - w * 0.04, y - w * 0.82, mx + w * 0.04, y, WH, lw); dome(img, mx, y - w * 0.84, w * 0.055, lw)
        for sgn in (-1, 1):
            rect(img, x + sgn * w * 0.44 - w * 0.1, y - w * 0.24, x + sgn * w * 0.44 + w * 0.1, y, WH, lw); dome(img, x + sgn * w * 0.44, y - w * 0.28, w * 0.1, lw)
        okt = [(x - w * 0.34, y), (x - w * 0.34, y - w * 0.3), (x - w * 0.24, y - w * 0.4), (x + w * 0.24, y - w * 0.4), (x + w * 0.34, y - w * 0.3), (x + w * 0.34, y)]
        cv2.fillPoly(img, [P16(okt)], WH, cv2.LINE_AA, 4); poly(img, okt, INK, lw, True)
        rect(img, x - w * 0.34, y - w * 0.3, x + w * 0.34, y - w * 0.24, (150, 156, 78), lw * 0.6)
        rect(img, x - w * 0.2, y - w * 0.48, x + w * 0.2, y - w * 0.4, WH, lw); dome(img, x, y - w * 0.56, w * 0.2, lw)
        for dx in (-0.2, 0, 0.2): rect(img, x + (dx - 0.045) * w, y - w * 0.17, x + (dx + 0.045) * w, y, (60, 56, 52), lw * 0.5)
    elif kind == "orangutan":       # hängt an einem Ast
        OR, FACE = (38, 104, 206), (150, 190, 226)
        poly(img, [(x - w * 0.62, y - w * 0.96), (x + w * 0.62, y - w * 0.92)], INK, lw * 3.4); poly(img, [(x - w * 0.62, y - w * 0.96), (x + w * 0.62, y - w * 0.92)], (60, 96, 130), lw * 1.8)
        for sgn in (-1, 1):
            arm = [(x + sgn * w * 0.15, y - w * 0.5), (x + sgn * w * 0.36, y - w * 0.7), (x + sgn * w * 0.3, y - w * 0.94)]; leg = [(x + sgn * w * 0.12, y - w * 0.12), (x + sgn * w * 0.28, y)]
            for pts in (arm, leg): poly(img, pts, INK, lw * 4.6); poly(img, pts, OR, lw * 2.8)
        ell(img, x, y - w * 0.32, w * 0.23, w * 0.29, 0, OR, lw); ell(img, x, y - w * 0.66, w * 0.17, w * 0.17, 0, OR, lw)
        ell(img, x, y - w * 0.63, w * 0.11, w * 0.115, 0, FACE, lw * 0.6)
        for sgn in (-1, 1): cv2.circle(img, tuple(P16((x + sgn * w * 0.045, y - w * 0.66))), max(1, int(w * 0.02 * 16)), INK, -1, cv2.LINE_AA, 4)
    elif kind == "kaffee":          # zwei Kaffeebohnen
        for bx, by, ang, colb in ((-0.2, -0.34, -35, (44, 74, 128)), (0.22, -0.22, 24, (34, 58, 104))):
            cx, cy = x + bx * w, y + by * w; ell(img, cx, cy, w * 0.27, w * 0.18, ang, colb, lw)
            ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            poly(img, [(cx - ca * w * 0.21, cy - sa * w * 0.21), (cx - ca * w * 0.07 + sa * w * 0.04, cy - sa * w * 0.07 - ca * w * 0.04),
                       (cx + ca * w * 0.07 - sa * w * 0.04, cy + sa * w * 0.07 + ca * w * 0.04), (cx + ca * w * 0.21, cy + sa * w * 0.21)], INK, lw * 1.1)
    elif kind == "surfer":          # Welle mit weißer Gischt und Surfer auf gelbem Brett
        wave = [(x - w * 0.62, y), (x - w * 0.5, y - w * 0.26), (x - w * 0.2, y - w * 0.55), (x + w * 0.15, y - w * 0.7), (x + w * 0.42, y - w * 0.62), (x + w * 0.52, y - w * 0.42),
                (x + w * 0.36, y - w * 0.5), (x + w * 0.16, y - w * 0.44), (x + w * 0.06, y - w * 0.2), (x + w * 0.3, y - w * 0.05), (x + w * 0.62, y)]
        cv2.fillPoly(img, [P16(wave)], (150, 112, 28), cv2.LINE_AA, 4)
        crest = [(x - w * 0.24, y - w * 0.5), (x - w * 0.02, y - w * 0.64), (x + w * 0.16, y - w * 0.69), (x + w * 0.42, y - w * 0.61), (x + w * 0.51, y - w * 0.43), (x + w * 0.36, y - w * 0.5), (x + w * 0.16, y - w * 0.45), (x + w * 0.02, y - w * 0.36)]
        cv2.fillPoly(img, [P16(crest)], (250, 250, 250), cv2.LINE_AA, 4); poly(img, crest, INK, lw * 0.7, True); poly(img, wave, INK, lw * 1.2, True)
        for fx, fy, fr in ((0.5, -0.3, 0.05), (0.4, -0.2, 0.04), (0.56, -0.16, 0.035), (-0.36, -0.5, 0.035)):
            ell(img, x + fx * w, y + fy * w, fr * w, fr * w, 0, (250, 250, 250), lw * 0.6)
        poly(img, [(x - w * 0.56, y - w * 0.04), (x - w * 0.3, y - w * 0.1), (x - w * 0.04, y - w * 0.04)], (250, 250, 250), lw * 1.2)
        ell(img, x - w * 0.22, y - w * 0.3, w * 0.26, w * 0.05, -30, (60, 200, 250), lw * 0.9)
        hip, sh = (x - w * 0.22, y - w * 0.53), (x - w * 0.17, y - w * 0.72)
        for pts in ([(x - w * 0.33, y - w * 0.25), hip, (x - w * 0.11, y - w * 0.37)], [hip, sh], [(x - w * 0.4, y - w * 0.68), sh, (x + w * 0.04, y - w * 0.75)]): poly(img, pts, INK, lw * 2.0)
        cv2.circle(img, tuple(P16((sh[0] + w * 0.02, sh[1] - w * 0.09))), int(w * 0.06 * 16), INK, -1, cv2.LINE_AA, 4)
    elif kind == "zwillingstuerme":  # Kuala Lumpur bei Nacht: zwei Türme mit Brücke, erleuchtete Fenster, Mond
        NAVY, TOWER, LICHT = (84, 50, 28), (120, 96, 78), (130, 226, 255)
        cv2.circle(img, tuple(P16((x, y - w * 0.66))), int(w * 0.78 * 16), NAVY, -1, cv2.LINE_AA, 4); cv2.circle(img, tuple(P16((x, y - w * 0.66))), int(w * 0.78 * 16), INK, max(1, int(round(lw * 1.2))), cv2.LINE_AA, 4)
        cv2.circle(img, tuple(P16((x + w * 0.46, y - w * 1.1))), int(w * 0.09 * 16), (214, 240, 250), -1, cv2.LINE_AA, 4)
        for sgn in (-1, 1):
            cx = x + sgn * w * 0.22
            prof = [(0.13, 0.0), (0.13, 0.78), (0.10, 0.80), (0.10, 0.96), (0.065, 0.98), (0.065, 1.08), (0.03, 1.10), (0.0, 1.30)]
            pts = [(cx - a_ * w, y - h_ * w) for a_, h_ in prof] + [(cx + a_ * w, y - h_ * w) for a_, h_ in prof[::-1]]
            cv2.fillPoly(img, [P16(pts)], TOWER, cv2.LINE_AA, 4); poly(img, pts, INK, lw, True)
            for row in range(9):
                for colx in (-0.07, 0.0, 0.07):
                    if (row * 3 + int(colx * 100) + (2 if sgn > 0 else 0)) % 4: cv2.circle(img, tuple(P16((cx + colx * w, y - (0.08 + row * 0.08) * w))), max(1, int(w * 0.017 * 16)), LICHT, -1, cv2.LINE_AA, 4)
        rect(img, x - w * 0.1, y - w * 0.5, x + w * 0.1, y - w * 0.44, (170, 178, 186), lw * 0.8)
        for sgn in (-1, 1): poly(img, [(x + sgn * w * 0.09, y - w * 0.3), (x, y - w * 0.44)], INK, lw)
    elif kind == "batakhaus":  # Stelzenhaus mit geschwungenem Satteldach
        for dx in (-0.3, 0, 0.3): poly(img, [(x + dx * w, y), (x + dx * w, y - w * 0.14)], INK, lw * 1.4)
        rect(img, x - w * 0.36, y - w * 0.36, x + w * 0.36, y - w * 0.12, (88, 120, 166), lw)
        roof = [(x - w * 0.6, y - w * 0.86), (x, y - w * 0.56), (x + w * 0.6, y - w * 0.86), (x + w * 0.42, y - w * 0.34), (x - w * 0.42, y - w * 0.34)]
        cv2.fillPoly(img, [P16(roof)], (58, 66, 150), cv2.LINE_AA, 4); poly(img, roof, INK, lw, True)

def draw_route(img, cam, km_to):
    """Linie bis km_to: dunkle Kontur, darüber Farbe. Fährabschnitte gestrichelt."""
    if km_to <= 0: return
    p, i = pos_at(km_to); pts = cam.scr(np.vstack([RXY[:i], p[None]])); kms = np.append(RKM[:i], km_to)
    segs, start = [], 0.0
    for fa, fb in C.get("faehre_km", []):
        segs.append((start, min(fa, km_to), False)); segs.append((fa, min(fb, km_to), True)); start = fb
    segs.append((start, km_to, False))
    for th, col in ((11 * U, INK), (6 * U, LINE)):
        for ka, kb, dash in segs:
            if kb <= ka: continue
            s = pts[(kms >= ka) & (kms <= kb)]
            if not dash: poly(img, s, col, th)
            else:
                for j in range(0, len(s) - 1, 6): poly(img, s[j:j + 4], col, th * 0.8)

def glow(img, c, r, col, strength):
    x, y = int(c[0]), int(c[1]); R_ = int(r * 2.2)
    x0, y0, x1, y1 = max(0, x - R_), max(0, y - R_), min(OW, x + R_), min(OH, y + R_)
    if x1 <= x0 or y1 <= y0: return
    yy, xx = np.mgrid[y0:y1, x0:x1]; d = np.hypot(xx - c[0], yy - c[1]) / r
    g = (np.exp(-d * d * 1.6) * strength)[..., None]
    img[y0:y1, x0:x1] = np.clip(img[y0:y1, x0:x1] + g * np.array(col, np.float32), 0, 255).astype(np.uint8)

def draw_pin(img, c, s, t):
    if s <= 0.01 or not (-200 < c[0] < OW + 200 and -200 < c[1] < OH + 200): return
    glow(img, c, (46 + 10 * math.sin(t * 4.2)) * U * s, GLOW, 0.75 * min(1, s))
    r = 17 * U * s; head = (c[0], c[1] - 40 * U * s)
    tri = [(head[0] - r * 0.86, head[1] + r * 0.5), (head[0] + r * 0.86, head[1] + r * 0.5), (c[0], c[1])]
    poly(img, tri, INK, 8 * U, True); cv2.circle(img, tuple(P16(head)), int((r + 4 * U) * 16), INK, -1, cv2.LINE_AA, 4)
    cv2.fillPoly(img, [P16(tri)], LINE, cv2.LINE_AA, 4); cv2.circle(img, tuple(P16(head)), int(r * 16), LINE, -1, cv2.LINE_AA, 4)
    cv2.circle(img, tuple(P16(head)), int(r * 0.42 * 16), CREAM, -1, cv2.LINE_AA, 4)

FONT = ImageFont.truetype(o.font, int(54 * U))
def label_patch(text):
    l, t, r, b = FONT.getbbox(text); pw, ph = int(26 * U), int(13 * U); sh = int(7 * U); lw = max(2, int(4 * U))
    w, h = r - l + 2 * pw, int(54 * U * 1.05) + 2 * ph
    im = Image.new("RGBA", (w + sh + lw, h + sh + lw), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([sh, sh, w + sh, h + sh], fill=(24, 26, 30, 255))
    d.rectangle([lw // 2, lw // 2, w, h], fill=(247, 240, 224, 255), outline=(24, 26, 30, 255), width=lw)
    d.text((pw - l, ph - int(4 * U)), text, font=FONT, fill=(24, 26, 30, 255))
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGBA2BGRA)

def blit(img, patch, x, y, alpha=1.0):
    h, w = patch.shape[:2]; x, y = int(x), int(y)
    x0, y0, x1, y1 = max(0, x), max(0, y), min(OW, x + w), min(OH, y + h)
    if x1 <= x0 or y1 <= y0 or alpha <= 0: return
    p = patch[y0 - y:y1 - y, x0 - x:x1 - x]; al = p[..., 3:4].astype(np.float32) / 255 * alpha
    img[y0:y1, x0:x1] = (img[y0:y1, x0:x1] * (1 - al) + p[..., :3] * al).astype(np.uint8)

def load_photo(path, label):
    im = cv2.imread(str(path)) if path else None
    if im is None:
        im = np.full((OH, OW, 3), (150, 140, 128), np.uint8); cv2.rectangle(im, (0, 0), (OW - 1, OH - 1), (110, 100, 90), int(40 * U))
        f = ImageFont.truetype(o.font, int(90 * U)); pil = Image.fromarray(im); d = ImageDraw.Draw(pil)
        for j, txt in enumerate((label, "FOTO FOLGT")):
            bb = f.getbbox(txt); d.text(((OW - bb[2]) / 2, OH / 2 - 110 * U + j * 120 * U), txt, font=f, fill=(235, 230, 222))
        return np.array(pil)
    h, w = im.shape[:2]; s = max(OW / w, OH / h); im = cv2.resize(im, (math.ceil(w * s), math.ceil(h * s)), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LANCZOS4)
    y, x = (im.shape[0] - OH) // 2, (im.shape[1] - OW) // 2; return im[y:y + OH, x:x + OW].copy()

BORDER = 0.035
def make_card(photo):
    b = int(OW * BORDER); lw = max(2, int(5 * U))
    card = np.full((OH + 2 * b, OW + 2 * b, 3), CREAM, np.uint8); card[b:b + OH, b:b + OW] = photo
    cv2.rectangle(card, (0, 0), (card.shape[1] - 1, card.shape[0] - 1), INK, lw * 2)
    cv2.rectangle(card, (b - lw, b - lw), (b + OW + lw - 1, b + OH + lw - 1), INK, lw)
    return card

def draw_card(img, card, centre, width, angle, alpha=1.0):
    """Kärtchen so legen, dass das Foto (ohne Rahmen) 'width' Pixel breit ist und um 'centre' liegt."""
    if alpha <= 0 or width < 4: return
    ch, cw = card.shape[:2]; k = width / OW
    M = cv2.getRotationMatrix2D((cw / 2, ch / 2), angle, k); M[0, 2] += centre[0] - cw / 2; M[1, 2] += centre[1] - ch / 2
    mask = cv2.warpAffine(np.full((ch, cw), 255, np.uint8), M, (OW, OH), flags=cv2.INTER_LINEAR)
    if k < 0.98:
        off = int(14 * U * min(1, (1 - k) * 3) + 1); sh = np.zeros_like(mask); sh[off:, off:] = mask[:-off, :-off]
        sa = (cv2.GaussianBlur(sh, (0, 0), 6 * U).astype(np.float32) / 255 * 0.45 * alpha)[..., None]
        img[:] = (img * (1 - sa)).astype(np.uint8)
    warped = cv2.warpAffine(card, M, (OW, OH), flags=cv2.INTER_AREA if k < 0.6 else cv2.INTER_LINEAR)
    al = (mask.astype(np.float32) / 255 * alpha)[..., None]
    img[:] = (img * (1 - al) + warped * al).astype(np.uint8)

class Writer:
    def __init__(s, path):
        s.p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "-",
                                "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(path)], stdin=subprocess.PIPE)
        s.n = 0
    def add(s, f): s.p.stdin.write(f.tobytes()); s.n += 1
    def close(s):
        s.p.stdin.close()
        if s.p.wait(): sys.exit("ffmpeg-Fehler")

STATIONEN = C["stationen"]
for st in STATIONEN: st["_pin"] = np.array([WP[st["pin"]]["x"], WP[st["pin"]]["y"]], np.float32)
LM_OFF, LM_W = np.array([-30.0, -3.0], np.float32), 30.0      # Wahrzeichen: Versatz zum Pin und Breite in Kartenpixeln

def scene(cam, km, t):
    """Karte mit allem, was immer da ist: Gelände, Wellen, Palmen, Gipfel, Wahrzeichen, Route bis km."""
    f = cv2.warpAffine(MAP, cam.M(), (OW, OH), flags=cv2.INTER_CUBIC if cam.k > 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    draw_waves(f, cam, t); draw_palms(f, cam, t); draw_peaks(f, cam)
    for st in STATIONEN:
        if st.get("wahrzeichen"):
            c = cam.scr(st["_pin"] + np.array(st.get("wahrzeichen_versatz", LM_OFF), np.float32))
            if -300 < c[0] < OW + 300 and -300 < c[1] < OH + 300: draw_landmark(f, st["wahrzeichen"], c, st.get("wahrzeichen_breite", LM_W) * cam.k)
    for e in C.get("wahrzeichen_extra", []):
        c = cam.scr(np.array([WP[e["pin"]]["x"], WP[e["pin"]]["y"]], np.float32) + np.array(e.get("versatz", [0, 0]), np.float32))
        if -300 < c[0] < OW + 300 and -300 < c[1] < OH + 300: draw_landmark(f, e["wahrzeichen"], c, e.get("breite", LM_W) * cam.k)
    draw_route(f, cam, km); return f

VW_LEG, VW_STOP = 1250.0, 760.0   # Ausschnittbreite in Kartenpixeln: unterwegs / am Ort
CARD_OFF, CARD_W = np.array([70.0, -104.0], np.float32), 150.0   # Kärtchen: Mitte relativ zum Pin, Fotobreite (Kartenpixel)
T = {"leg_min": 2.5, "leg_max": 6.0, "pop": 0.6, "label": 0.5, "card": 0.9, "hold": 1.4, "zoom": 2.2, "out_zoom": 2.0, "out_hold": 0.8}

def stop_frame(cam, km, st, card, lab, t, pop=1.0, lab_a=1.0, card_a=1.0, zoom_t=0.0):
    f = scene(cam, km, t); pin = st["_pin"]
    for prev in st["davor"]: draw_pin(f, cam.scr(prev), 0.55, 0)
    ps = cam.scr(pin); draw_pin(f, ps, pop, t)
    if lab_a > 0:
        lx = ps[0] + 30 * U if ps[0] + 30 * U + lab.shape[1] < OW - 10 * U else ps[0] - 30 * U - lab.shape[1]
        blit(f, lab, lx - (1 - ease(lab_a)) * 24 * U, ps[1] + 6 * U, ease(lab_a) * (1 - clamp(zoom_t * 3)))
    if card_a > 0:
        calm = 1 - ease(clamp(zoom_t * 1.5))                                     # im Anflug wird das Kärtchen ruhig und gerade
        cm = pin + CARD_OFF + np.array([0, math.sin(t * 2.1) * 2.2 * calm], np.float32)
        c = cam.scr(cm); w = CARD_W * cam.k * (back(clamp(card_a)) if card_a < 1 else 1.0)
        if zoom_t < 0.25:  # Fähnchen vom Kärtchen zum Pin
            by = c[1] + w * 9 / 32 + w * BORDER
            cv2.fillPoly(f, [P16([(c[0] - 34 * U, by - 2), (c[0] - 4 * U, by - 2), (ps[0] + 4 * U, ps[1] - 64 * U)])], INK, cv2.LINE_AA, 4)
        draw_card(f, card, c, w, (-4.0 + math.sin(t * 1.3) * 1.2) * calm, clamp(card_a * 2))
    return f

def render_stop(st, km_from, cam_from):
    pin = st["_pin"]; km_to = st["route_km"]
    photo = load_photo(st.get("foto"), st["label"]); card = make_card(photo); lab = label_patch(st["label"])
    cam_stop = Cam(pin[0] + 22, pin[1] - 62, VW_STOP).fix()
    cam_card = Cam(pin[0] + CARD_OFF[0], pin[1] + CARD_OFF[1], CARD_W)                # Foto füllt das Bild
    w = Writer(out / f"{st['id']}_in.mp4"); t = 0.0; dt = 1 / FPS
    leg = clamp((km_to - km_from) / 90.0, T["leg_min"], T["leg_max"]) if km_to > km_from else 0.0; n = int(leg * FPS)
    for i in range(n):   # a) Linie
        u = ease((i + 1) / n); km = km_from + (km_to - km_from) * u; head, _ = pos_at(km); g = math.sin(math.pi * (i + 1) / n)
        look, _ = pos_at(min(km_to, km + 25))
        follow = Cam(head[0] * 0.6 + look[0] * 0.4, head[1] * 0.6 + look[1] * 0.4, VW_STOP + (VW_LEG - VW_STOP) * g).fix()
        cam = mix(mix(cam_from, follow, ease(clamp((i + 1) / n * 2.5))), cam_stop, ease(clamp(((i + 1) / n - 0.7) / 0.3)))
        f = scene(cam, km, t)
        for prev in st["davor"]: draw_pin(f, cam.scr(prev), 0.55, 0)
        hs = cam.scr(head); glow(f, hs, 26 * U, GLOW, 0.8); cv2.circle(f, (int(hs[0]), int(hs[1])), int(7 * U), CREAM, -1, cv2.LINE_AA)
        w.add(f); t += dt
    for name, dur in (("pop", T["pop"]), ("label", T["label"]), ("card", T["card"]), ("hold", T["hold"])):   # b) c)
        for i in range(int(dur * FPS)):
            u = (i + 1) / int(dur * FPS)
            w.add(stop_frame(cam_stop, km_to, st, card, lab, t, pop=back(u) if name == "pop" else 1.0,
                             lab_a=0 if name == "pop" else (u if name == "label" else 1), card_a=u if name == "card" else (1 if name == "hold" else 0))); t += dt
    n = int(T["zoom"] * FPS)
    for i in range(n):   # d) Flug in die Stadt und ins Foto
        u = (i + 1) / n; f = stop_frame(fly(cam_stop, cam_card, ease(u)), km_to, st, card, lab, t, zoom_t=u)
        w.add(photo if i == n - 1 else f); t += dt
    w.close(); n_in = w.n
    w = Writer(out / f"{st['id']}_out.mp4"); n = int(T["out_zoom"] * FPS)
    for i in range(n):
        u = 1 - i / n; f = stop_frame(fly(cam_stop, cam_card, ease(u)), km_to, st, card, lab, t, zoom_t=u)
        w.add(photo if i == 0 else f); t += dt
    for i in range(int(T["out_hold"] * FPS)):
        u = (i + 1) / int(T["out_hold"] * FPS); w.add(stop_frame(cam_stop, km_to, st, card, lab, t, card_a=1 - u * 0.999, lab_a=1)); t += dt
    w.close(); print(f"{st['id']}: _in {n_in / FPS:.1f} s, _out {w.n / FPS:.1f} s"); return cam_stop

def render_flug():
    """Vorspann (Drehbuch 1.10): beginnt bildfüllend mit dem letzten Bild aus Kuala Lumpur (Türme bei Nacht), die Kamera
    fährt heraus auf die Karte, der gestrichelte Flugbogen wächst nach Banda Aceh, die Kamera fährt dort wieder hinein."""
    fl = C["flug"]; p0 = np.array([WP[fl["von"]]["x"], WP[fl["von"]]["y"]], np.float32); p1 = np.array([WP[fl["nach"]]["x"], WP[fl["nach"]]["y"]], np.float32)
    ctrl = (p0 + p1) / 2 + np.array([0, -260.0]); ts = np.linspace(0, 1, 160)[:, None]
    arc = (1 - ts) ** 2 * p0 + 2 * (1 - ts) * ts * ctrl + ts ** 2 * p1
    full = Cam(MW / 2, MH / 2, MW).fix(); end = Cam(p1[0] + 22, p1[1] - 62, VW_STOP).fix(); lab = label_patch(fl.get("label", fl["von"].upper()))
    cam_kl = Cam(p0[0] + 22, p0[1] - 62, VW_STOP).fix(); cam_card = Cam(p0[0] + CARD_OFF[0], p0[1] + CARD_OFF[1], CARD_W)
    photo = load_photo(fl.get("foto"), fl.get("label", fl["von"].upper())); card = make_card(photo)
    w = Writer(out / "00_flug.mp4"); t = 0.0; dt = 1 / FPS
    def kl_frame(cam, card_a, zoom_t):
        f = scene(cam, 0, t); a0 = cam.scr(p0)
        cv2.circle(f, (int(a0[0]), int(a0[1])), int(9 * U), INK, -1, cv2.LINE_AA); cv2.circle(f, (int(a0[0]), int(a0[1])), int(5 * U), CREAM, -1, cv2.LINE_AA)
        lx = a0[0] + 26 * U if a0[0] + 26 * U + lab.shape[1] < OW - 10 * U else a0[0] - 26 * U - lab.shape[1]
        blit(f, lab, lx, a0[1] + 10 * U, 1 - clamp(zoom_t * 3))
        if card_a > 0:
            calm = 1 - ease(clamp(zoom_t * 1.5)); c = cam.scr(p0 + CARD_OFF)
            draw_card(f, card, c, CARD_W * cam.k, -4.0 * calm, clamp(card_a))
        return f
    n = int(fl.get("raus", 2.0) * FPS)
    for i in range(n):                                   # aus dem Bild heraus auf die Karte
        u = 1 - i / n; f = kl_frame(fly(cam_kl, cam_card, ease(u)), 1.0, u); w.add(photo if i == 0 else f); t += dt
    n = int(fl.get("halt", 0.8) * FPS)
    for i in range(n): w.add(kl_frame(cam_kl, 1 - (i + 1) / n, 0.0)); t += dt      # Kärtchen blendet aus
    n = int(fl["dauer"] * FPS)
    for i in range(n):                                   # Flugbogen, Kamera weit, dann hinein nach Banda Aceh
        u = (i + 1) / n; cam = mix(mix(cam_kl, full, ease(clamp(u / 0.3))), end, ease(clamp((u - 0.55) / 0.45)))
        f = scene(cam, 0, t); kk = int(ease(clamp((u - 0.08) / 0.72)) * 159); s_ = cam.scr(arc[:kk + 1])
        for j in range(0, kk, 6):
            poly(f, s_[j:j + 4], INK, 9 * U); poly(f, s_[j:j + 4], CREAM, 5 * U)
        a0 = cam.scr(p0); cv2.circle(f, (int(a0[0]), int(a0[1])), int(9 * U), INK, -1, cv2.LINE_AA); cv2.circle(f, (int(a0[0]), int(a0[1])), int(5 * U), CREAM, -1, cv2.LINE_AA)
        lx = a0[0] + 26 * U if a0[0] + 26 * U + lab.shape[1] < OW - 10 * U else a0[0] - 26 * U - lab.shape[1]
        blit(f, lab, lx, a0[1] + 10 * U, 1 - clamp((u - 0.55) / 0.2))
        h = s_[-1]; glow(f, h, 24 * U, GLOW, 0.8); cv2.circle(f, (int(h[0]), int(h[1])), int(6 * U), CREAM, -1, cv2.LINE_AA)
        w.add(f); t += dt
    w.close(); print(f"00_flug: {w.n / FPS:.1f} s"); return end

nur = set(o.nur.split(",")) if o.nur else None
cam = render_flug() if (not nur or "flug" in nur) else Cam(STATIONEN[0]["_pin"][0], STATIONEN[0]["_pin"][1], VW_STOP).fix()
km, davor = 0.0, []
for st in STATIONEN:
    st["davor"] = list(davor)
    if not nur or st["id"] in nur: cam = render_stop(st, km, cam)
    else: cam = Cam(st["_pin"][0] + 22, st["_pin"][1] - 62, VW_STOP).fix()
    km = st["route_km"]; davor.append(st["_pin"])
