#!/usr/bin/env python3
"""Animierte Sumatra-Karte: je Station eine wiederverwendbare Folge
  a) Routenlinie zeichnet sich entlang der GPX-Strecke bis zum Ort (Kamera folgt),
  b) Pin poppt auf und leuchtet, Ortsname im Kasten,
  c) gerahmtes Foto-Kärtchen schwebt über dem Pin,
  d) Kamera fährt in das Foto hinein (letztes Bild = Foto bildfüllend) -> <id>_in.mp4
     und am Kapitelende wieder heraus auf die Karte (erstes Bild = Foto bildfüllend) -> <id>_out.mp4.
Die Szene liegt im Schnitt zwischen _in und _out. Route, Pins und Schrift werden im Bildraum gezeichnet
(scharf bei jedem Zoom); die Karte selbst ist nur Hintergrund und austauschbar (--karte).
Aufruf: python3 -I scripts/karte_anim.py <karte.json> <karte.png> <stops.json> <out_ordner> [--nur id,id] [--vorschau]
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
out = Path(o.out); out.mkdir(parents=True, exist_ok=True)
INK, LINE, CREAM, GLOW = (30, 26, 24), (44, 62, 226), (224, 240, 247), (90, 200, 255)  # BGR

ease = lambda t: t * t * (3 - 2 * t)                       # weich an/aus
def back(t, s=1.9): t -= 1; return 1 + t * t * ((s + 1) * t + s)  # Überschwinger für Pop
clamp = lambda v, a_=0.0, b=1.0: max(a_, min(b, v))

def pos_at(km):
    i = int(np.searchsorted(RKM, km)); i = max(1, min(len(RKM) - 1, i))
    f = (km - RKM[i - 1]) / max(1e-6, RKM[i] - RKM[i - 1]); return RXY[i - 1] + (RXY[i] - RXY[i - 1]) * clamp(f), i

class Cam:
    """Sicht auf die Karte: Mittelpunkt (Kartenpixel) und Breite des Ausschnitts in Kartenpixeln."""
    def __init__(s, cx, cy, vw): s.cx, s.cy, s.vw = cx, cy, vw
    def fix(s):
        s.vw = min(s.vw, MW); vh = s.vw * OH / OW
        s.cx = clamp(s.cx, s.vw / 2, MW - s.vw / 2); s.cy = clamp(s.cy, vh / 2, MH - vh / 2); return s
    def M(s):
        k = OW / s.vw; return np.array([[k, 0, OW / 2 - s.cx * k], [0, k, OH / 2 - s.cy * k]], np.float32)
    def scr(s, p):
        k = OW / s.vw; p = np.asarray(p, np.float32); return (p - (s.cx, s.cy)) * k + (OW / 2, OH / 2)
def mix(a_, b, t): return Cam(a_.cx + (b.cx - a_.cx) * t, a_.cy + (b.cy - a_.cy) * t, math.exp(math.log(a_.vw) + (math.log(b.vw) - math.log(a_.vw)) * t)).fix()

def poly(img, pts, col, th):
    if len(pts) > 1: cv2.polylines(img, [np.round(pts * 16).astype(np.int32)], False, col, max(1, int(round(th))), cv2.LINE_AA, 4)

def draw_route(img, cam, km_to):
    """Linie bis km_to: dunkle Kontur, darüber Farbe (Ligne claire). Fährabschnitte gestrichelt."""
    if km_to <= 0: return
    p, i = pos_at(km_to); pts = cam.scr(np.vstack([RXY[:i], p[None]])); kms = np.append(RKM[:i], km_to)
    segs, start = [], 0.0
    for fa, fb in C.get("faehre_km", []):
        segs.append((start, min(fa, km_to), False)); segs.append((fa, min(fb, km_to), True)); start = fb
    segs.append((start, km_to, False))
    for th, col in ((11 * U, INK), (6 * U, LINE)):
        for ka, kb, dash in segs:
            if kb <= ka: continue
            m = (kms >= ka) & (kms <= kb); s = pts[m]
            if not dash: poly(img, s, col, th)
            else:
                for j in range(0, len(s) - 1, 6): poly(img, s[j:j + 4], col, th * 0.8)

def glow(img, c, r, col, strength):
    """Leuchten nur in einem kleinen Ausschnitt rechnen."""
    x, y = int(c[0]), int(c[1]); R_ = int(r * 2.2)
    x0, y0, x1, y1 = max(0, x - R_), max(0, y - R_), min(OW, x + R_), min(OH, y + R_)
    if x1 <= x0 or y1 <= y0: return
    yy, xx = np.mgrid[y0:y1, x0:x1]; d = np.hypot(xx - c[0], yy - c[1]) / r
    g = (np.exp(-d * d * 1.6) * strength)[..., None]
    img[y0:y1, x0:x1] = np.clip(img[y0:y1, x0:x1] + g * np.array(col, np.float32), 0, 255).astype(np.uint8)

def draw_pin(img, c, s, t):
    """Tropfen-Pin, Spitze auf c. s = Größe 0..1 (Pop), t = Zeit für das Pulsieren."""
    if s <= 0.01: return
    glow(img, c, (46 + 10 * math.sin(t * 4.2)) * U * s, GLOW, 0.75 * min(1, s))
    r = 17 * U * s; head = (c[0], c[1] - 40 * U * s)
    tri = np.array([[head[0] - r * 0.86, head[1] + r * 0.5], [head[0] + r * 0.86, head[1] + r * 0.5], [c[0], c[1]]], np.float32)
    for th, col in ((8 * U, INK), (0, LINE)):
        if th:
            cv2.polylines(img, [np.round(tri * 16).astype(np.int32)], True, col, int(th), cv2.LINE_AA, 4)
            cv2.circle(img, (int(head[0] * 16), int(head[1] * 16)), int((r + 4 * U) * 16), col, -1, cv2.LINE_AA, 4)
        else:
            cv2.fillPoly(img, [np.round(tri * 16).astype(np.int32)], col, cv2.LINE_AA, 4)
            cv2.circle(img, (int(head[0] * 16), int(head[1] * 16)), int(r * 16), col, -1, cv2.LINE_AA, 4)
    cv2.circle(img, (int(head[0] * 16), int(head[1] * 16)), int(r * 0.42 * 16), CREAM, -1, cv2.LINE_AA, 4)

FONT = ImageFont.truetype(o.font, int(54 * U))
def label_patch(text):
    """Ortsname im Kasten: creme, dunkle Kontur, versetzter Schatten (Comic-Textkasten). RGBA."""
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
    """Foto auf Ausgabegröße (16:9, mittig beschnitten). Ohne Foto: Platzhalter."""
    im = cv2.imread(str(path)) if path else None
    if im is None:
        im = np.full((OH, OW, 3), (150, 140, 128), np.uint8); cv2.rectangle(im, (0, 0), (OW - 1, OH - 1), (110, 100, 90), int(40 * U))
        f = ImageFont.truetype(o.font, int(90 * U)); pil = Image.fromarray(im); d = ImageDraw.Draw(pil)
        for k, txt in enumerate((label, "FOTO FOLGT")):
            bb = f.getbbox(txt); d.text(((OW - bb[2]) / 2, OH / 2 - 110 * U + k * 120 * U), txt, font=f, fill=(235, 230, 222))
        return np.array(pil)
    h, w = im.shape[:2]; s = max(OW / w, OH / h); im = cv2.resize(im, (math.ceil(w * s), math.ceil(h * s)), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LANCZOS4)
    y, x = (im.shape[0] - OH) // 2, (im.shape[1] - OW) // 2; return im[y:y + OH, x:x + OW].copy()

BORDER = 0.035  # Rahmenbreite relativ zur Fotobreite
def make_card(photo):
    b = int(OW * BORDER); lw = max(2, int(5 * U))
    card = np.full((OH + 2 * b, OW + 2 * b, 3), CREAM, np.uint8); card[b:b + OH, b:b + OW] = photo
    cv2.rectangle(card, (0, 0), (card.shape[1] - 1, card.shape[0] - 1), INK, lw * 2)
    cv2.rectangle(card, (b - lw, b - lw), (b + OW + lw - 1, b + OH + lw - 1), INK, lw)
    return card, b

def draw_card(img, card, b, centre, width, angle, alpha=1.0):
    """Kärtchen so legen, dass das Foto (ohne Rahmen) 'width' Pixel breit ist und um 'centre' liegt."""
    if alpha <= 0 or width < 4: return
    ch, cw = card.shape[:2]; k = width / OW
    M = cv2.getRotationMatrix2D((cw / 2, ch / 2), angle, k); M[0, 2] += centre[0] - cw / 2; M[1, 2] += centre[1] - ch / 2
    mask = cv2.warpAffine(np.full((ch, cw), 255, np.uint8), M, (OW, OH), flags=cv2.INTER_LINEAR)
    if alpha < 1 or k < 0.98:  # Schatten nur solange das Kärtchen schwebt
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

def base(cam): return cv2.warpAffine(MAP, cam.M(), (OW, OH), flags=cv2.INTER_LINEAR if cam.vw < OW * 1.2 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)

VW_LEG, VW_STOP = 1250.0, 760.0   # Ausschnittbreite in Kartenpixeln: unterwegs / am Ort
T = {"leg_min": 2.5, "leg_max": 6.0, "pop": 0.6, "label": 0.5, "card": 0.9, "hold": 1.2, "zoom": 1.4, "out_zoom": 1.4, "out_hold": 0.8}

def card_state(cam, pin, t, zoom_t):
    """Lage des Kärtchens: schwebt über dem Pin (leichtes Wippen, schräg), fährt bei zoom_t -> 1 bildfüllend in die Mitte."""
    ps = cam.scr(pin); bob = math.sin(t * 2.1) * 7 * U
    c0 = np.array([clamp(ps[0], 300 * U, OW - 300 * U), max(190 * U, ps[1] - 265 * U + bob)]); w0, a0 = 400 * U, -4.0 + math.sin(t * 1.3) * 1.2
    z = ease(clamp(zoom_t))
    return c0 + (np.array([OW / 2, OH / 2]) - c0) * z, math.exp(math.log(w0) + (math.log(OW) - math.log(w0)) * z), a0 * (1 - z)

def stop_frame(cam, km, st, pin, card, b, lab, t, pop=1.0, lab_a=1.0, card_a=1.0, zoom_t=0.0):
    f = base(cam); draw_route(f, cam, km)
    for prev in st["davor"]: draw_pin(f, cam.scr(prev), 0.55, 0)           # frühere Stationen klein
    ps = cam.scr(pin); draw_pin(f, ps, pop, t)
    if lab_a > 0:
        lx = ps[0] + 30 * U if ps[0] + 30 * U + lab.shape[1] < OW - 10 * U else ps[0] - 30 * U - lab.shape[1]
        blit(f, lab, lx - (1 - ease(lab_a)) * 24 * U, ps[1] - 34 * U, ease(lab_a) * (1 - clamp(zoom_t * 2.5)))
    if card_a > 0:
        c, w, ang = card_state(cam, pin, t, zoom_t); pop_c = back(clamp(card_a))
        if zoom_t <= 0:  # Fähnchen zum Pin
            tip = np.array([[c[0] - 16 * U, c[1] + w * 9 / 32], [c[0] + 16 * U, c[1] + w * 9 / 32], [ps[0], ps[1] - 62 * U]], np.float32)
            cv2.fillPoly(f, [np.round(tip * 16).astype(np.int32)], INK, cv2.LINE_AA, 4)
        draw_card(f, card, b, c, w * (pop_c if zoom_t <= 0 else 1), ang, clamp(card_a * 2))
    return f

def render_stop(st, km_from, cam_from):
    pin = np.array([WP[st["pin"]]["x"], WP[st["pin"]]["y"]], np.float32); km_to = st["route_km"]
    photo = load_photo(st.get("foto"), st["label"]); card, b = make_card(photo); lab = label_patch(st["label"])
    cam_stop = Cam(pin[0], pin[1] - VW_STOP * 0.10, VW_STOP).fix()
    w = Writer(out / f"{st['id']}_in.mp4"); t = 0.0; dt = 1 / FPS
    # a) Linie
    leg = clamp((km_to - km_from) / 90.0, T["leg_min"], T["leg_max"]) if km_to > km_from else 0.0
    n = int(leg * FPS)
    for i in range(n):
        u = ease((i + 1) / n); km = km_from + (km_to - km_from) * u; head, _ = pos_at(km)
        g = math.sin(math.pi * (i + 1) / n)                           # unterwegs weiter auf, am Ort enger
        look, _ = pos_at(min(km_to, km + 25))
        follow = Cam(head[0] * 0.6 + look[0] * 0.4, head[1] * 0.6 + look[1] * 0.4, VW_STOP + (VW_LEG - VW_STOP) * g).fix()
        cam = mix(mix(cam_from, follow, ease(clamp((i + 1) / n * 2.5))), cam_stop, ease(clamp(((i + 1) / n - 0.7) / 0.3)))
        f = base(cam); draw_route(f, cam, km)
        for prev in st["davor"]: draw_pin(f, cam.scr(prev), 0.55, 0)
        hs = cam.scr(head); glow(f, hs, 26 * U, GLOW, 0.8); cv2.circle(f, (int(hs[0]), int(hs[1])), int(7 * U), CREAM, -1, cv2.LINE_AA)
        w.add(f); t += dt
    # b) Pin + Name, c) Kärtchen, Halt
    for name, dur in (("pop", T["pop"]), ("label", T["label"]), ("card", T["card"]), ("hold", T["hold"])):
        for i in range(int(dur * FPS)):
            u = (i + 1) / int(dur * FPS)
            w.add(stop_frame(cam_stop, km_to, st, pin, card, b, lab, t,
                             pop=back(u) if name == "pop" else 1.0, lab_a=0 if name == "pop" else (u if name == "label" else 1),
                             card_a=u if name == "card" else (1 if name == "hold" else 0))); t += dt
    # d) hinein ins Foto
    cam_in = Cam(pin[0], pin[1] - VW_STOP * 0.05, VW_STOP * 0.55).fix(); n = int(T["zoom"] * FPS)
    for i in range(n):
        u = (i + 1) / n; f = stop_frame(mix(cam_stop, cam_in, ease(u)), km_to, st, pin, card, b, lab, t, zoom_t=u)
        w.add(photo if i == n - 1 else f); t += dt        # letztes Bild exakt das Foto
    w.close(); n_in = w.n
    # heraus aus dem Foto
    w = Writer(out / f"{st['id']}_out.mp4"); n = int(T["out_zoom"] * FPS)
    for i in range(n):
        u = 1 - i / n; f = stop_frame(mix(cam_stop, cam_in, ease(u)), km_to, st, pin, card, b, lab, t, zoom_t=u)
        w.add(photo if i == 0 else f); t += dt
    for i in range(int(T["out_hold"] * FPS)):
        u = (i + 1) / int(T["out_hold"] * FPS)
        w.add(stop_frame(cam_stop, km_to, st, pin, card, b, lab, t, card_a=1 - u, lab_a=1)); t += dt
    w.close(); print(f"{st['id']}: _in {n_in / FPS:.1f} s, _out {w.n / FPS:.1f} s"); return cam_stop

def render_flug():
    """Vorspann: gestrichelter Flugbogen Kuala Lumpur -> Banda Aceh auf der ganzen Karte (Drehbuch 1.10)."""
    fl = C["flug"]; p0 = np.array([WP[fl["von"]]["x"], WP[fl["von"]]["y"]], np.float32); p1 = np.array([WP[fl["nach"]]["x"], WP[fl["nach"]]["y"]], np.float32)
    ctrl = (p0 + p1) / 2 + np.array([0, -260.0]); ts = np.linspace(0, 1, 160)[:, None]
    arc = (1 - ts) ** 2 * p0 + 2 * (1 - ts) * ts * ctrl + ts ** 2 * p1
    full = Cam(MW / 2, MH / 2, MW).fix(); end = Cam(p1[0], p1[1], VW_STOP).fix(); lab = label_patch(fl["von"].upper())
    w = Writer(out / "00_flug.mp4"); n = int(fl["dauer"] * FPS)
    for i in range(n):
        u = (i + 1) / n; cam = mix(full, end, ease(clamp((u - 0.55) / 0.45))); f = base(cam); k = int(ease(clamp(u / 0.8)) * 159)
        s = cam.scr(arc[:k + 1])
        for j in range(0, k, 6):
            poly(f, s[j:j + 4], INK, 9 * U); poly(f, s[j:j + 4], CREAM, 5 * U)
        a0 = cam.scr(p0); cv2.circle(f, (int(a0[0]), int(a0[1])), int(9 * U), INK, -1, cv2.LINE_AA); cv2.circle(f, (int(a0[0]), int(a0[1])), int(5 * U), CREAM, -1, cv2.LINE_AA)
        lx = a0[0] + 20 * U if a0[0] + 20 * U + lab.shape[1] < OW - 10 * U else a0[0] - 20 * U - lab.shape[1]   # nahe am rechten Rand: Kasten links vom Punkt
        blit(f, lab, lx, a0[1] - 30 * U, clamp(u * 4) * (1 - clamp((u - 0.55) / 0.2)))
        h = s[-1]; glow(f, h, 24 * U, GLOW, 0.8); cv2.circle(f, (int(h[0]), int(h[1])), int(6 * U), CREAM, -1, cv2.LINE_AA)
        w.add(f)
    w.close(); print(f"00_flug: {w.n / FPS:.1f} s"); return end

nur = set(o.nur.split(",")) if o.nur else None
cam = render_flug() if (not nur or "flug" in nur) else Cam(WP["Banda Aceh"]["x"], WP["Banda Aceh"]["y"], VW_STOP).fix()
km, davor = 0.0, []
for st in C["stationen"]:
    st["davor"] = list(davor); pin = np.array([WP[st["pin"]]["x"], WP[st["pin"]]["y"]], np.float32)
    if not nur or st["id"] in nur: cam = render_stop(st, km, cam)
    else: cam = Cam(pin[0], pin[1] - VW_STOP * 0.10, VW_STOP).fix()
    km = st["route_km"]; davor.append(pin)
