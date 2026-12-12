#!/usr/bin/env python3
"""Maßstabsgetreue Topografie-Karte Nordsumatra / Straße von Malakka (Web-Mercator) und Projektion der GPX-Route.
Gelände aus Höhenkacheln (Terrarium, Zoom 9: SRTM/GEBCO, frei), Flüsse aus Natural Earth 10m (gemeinfrei).
Look nach Vorlage Akos 12.12.: helles Tiefland, grünes Bergland mit Schummerung, Inselname längs der Insel.
Route, Pins, Palmen, Wellen, Wahrzeichen und Ortsnamen zeichnet scripts/karte_anim.py im Bildraum darüber.
Aufruf: python3 -I scripts/karte_basis.py <ne_ordner> <dem_ordner> <route.gpx> <out_ordner> [--insel SUMATRA]
Ausgabe: topo.png, topo_route.jpg (Kontrolle), karte.json (Ausschnitt, Route in Pixeln, Wegpunkte, Palmen, Wellen, Gipfel)."""
import argparse, json, math, re, sys
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

a = argparse.ArgumentParser(); a.add_argument("ne"); a.add_argument("dem"); a.add_argument("gpx"); a.add_argument("out")
a.add_argument("--size", default="2816x1584"); a.add_argument("--lon", default="94.0,103.0"); a.add_argument("--latmid", type=float, default=3.63)
a.add_argument("--insel", default="SUMATRA"); a.add_argument("--faehre", default="1083.2-1093.1", help="Fährabschnitte in Routen-km, z. B. 1083.2-1093.1,…"); a.add_argument("--zoom", type=int, default=9)
a.add_argument("--font", default=str(Path(__file__).resolve().parent.parent / "assets/fonts/CrimsonText-BoldItalic.ttf"))
o = a.parse_args()
W, H = map(int, o.size.split("x")); lon0, lon1 = map(float, o.lon.split(","))
merc = lambda lat: math.degrees(math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)))
sx = W / (lon1 - lon0); ymid = merc(o.latmid)
def px(lon, lat): return ((lon - lon0) * sx, H / 2 - (merc(lat) - ymid) * sx)
inv = lambda y: math.degrees(2 * math.atan(math.exp(math.radians(ymid + (H / 2 - y) / sx))) - math.pi / 2)
lat_top, lat_bot = inv(0), inv(H)
out = Path(o.out); out.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(2018)

# --- Höhenmodell: Kacheln zu einem Mosaik, dann affin in den Kartenausschnitt -------------------------------
tiles = {}
for f in Path(o.dem).glob(f"{o.zoom}_*_*.png"):
    _, tx, ty = f.stem.split("_"); tiles[(int(tx), int(ty))] = f
if not tiles: sys.exit("keine Höhenkacheln gefunden")
tx0, tx1 = min(t[0] for t in tiles), max(t[0] for t in tiles); ty0, ty1 = min(t[1] for t in tiles), max(t[1] for t in tiles)
mos = np.zeros(((ty1 - ty0 + 1) * 256, (tx1 - tx0 + 1) * 256), np.float32)
for (tx, ty), f in tiles.items():
    t = cv2.imread(str(f)).astype(np.float32)  # BGR
    mos[(ty - ty0) * 256:(ty - ty0 + 1) * 256, (tx - tx0) * 256:(tx - tx0 + 1) * 256] = t[..., 2] * 256 + t[..., 1] + t[..., 0] / 256 - 32768
world = 256 * 2 ** o.zoom; k = world / 360.0
M = np.array([[k / sx, 0, (lon0 + 180) / 360 * world - tx0 * 256], [0, k / sx, world / 2 - (ymid + H / 2 / sx) * k - ty0 * 256]], np.float32)
if M[0, 2] < 0 or M[1, 2] < 0 or M[0, 2] + W * k / sx > mos.shape[1] or M[1, 2] + H * k / sx > mos.shape[0]: sys.exit("Höhenkacheln decken den Ausschnitt nicht ab")
ele = cv2.warpAffine(mos, M, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)

# Seen: ebene Flächen im Bergland (im Höhenmodell eingeebnet)
k5 = np.ones((5, 5), np.uint8)
flat = ((cv2.dilate(ele, k5) - cv2.erode(ele, k5)) < 0.6) & (ele > 100)
flat = cv2.morphologyEx(flat.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(flat, 8)
lake = np.zeros((H, W), bool)
for i in range(1, n):
    if st[i, cv2.CC_STAT_AREA] > 90: lake |= lab == i
lake = cv2.dilate(lake.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & (cv2.dilate(ele, k5) - cv2.erode(ele, k5) < 25)
# große Seen zusätzlich aus Natural Earth (Tobasee mit Samosir als Insel): das Höhenmodell ist dort nicht überall eben
nel = np.zeros((H, W), np.uint8)
for f_ in json.loads((Path(o.ne) / "ne_10m_lakes.geojson").read_text(encoding="utf-8"))["features"]:
    g_ = f_.get("geometry") or {}
    for poly_ in ([g_["coordinates"]] if g_.get("type") == "Polygon" else g_.get("coordinates", []) if g_.get("type") == "MultiPolygon" else []):
        if any(lon0 < x < lon1 and lat_bot < y < lat_top for x, y in poly_[0]):
            cv2.fillPoly(nel, [np.array([[int(round(v)) for v in px(x, y)] for x, y in poly_[0]], np.int32)], 1)
            for hole in poly_[1:]: cv2.fillPoly(nel, [np.array([[int(round(v)) for v in px(x, y)] for x, y in hole], np.int32)], 0)
lake |= nel.astype(bool) & (ele > 100)
# Die Route ist die Wahrheit: wo sie fährt (außer Fähre), ist Land – korrigiert grobe Uferlinien
_tp = [(float(la), float(lo)) for la, lo in re.findall(r'<trkpt lat="([-\d.]+)" lon="([-\d.]+)"', Path(o.gpx).read_text(encoding="utf-8", errors="replace"))]
_km, _fa = 0.0, [tuple(map(float, f.split("-"))) for f in o.faehre.split(",") if f]
ufer = np.zeros((H, W), np.uint8)
for i_ in range(1, len(_tp)):
    r_ = math.radians; h_ = math.sin(r_(_tp[i_][0] - _tp[i_ - 1][0]) / 2) ** 2 + math.cos(r_(_tp[i_ - 1][0])) * math.cos(r_(_tp[i_][0])) * math.sin(r_(_tp[i_][1] - _tp[i_ - 1][1]) / 2) ** 2
    _km += 2 * 6371.0 * math.asin(math.sqrt(h_))
    if not any(fa - 0.3 <= _km <= fb + 0.3 for fa, fb in _fa):
        cv2.line(ufer, tuple(int(v) for v in px(_tp[i_ - 1][1], _tp[i_ - 1][0])), tuple(int(v) for v in px(_tp[i_][1], _tp[i_][0])), 1, 7)
lake &= ~ufer.astype(bool)
land = ((ele > 0.5) | ufer.astype(bool)) & ~lake
# Küste glätten und Kleinstflächen entfernen (Mangrovenküste ergibt sonst Pixelkrümel)
land = (cv2.GaussianBlur((land | lake).astype(np.float32), (0, 0), 1.1) > 0.5)
for inv_, mn in ((True, 60), (False, 16)):
    n, lab, st, _ = cv2.connectedComponentsWithStats((~land if inv_ else land).astype(np.uint8), 4)
    klein = np.isin(lab, [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] < mn]); land[klein] = inv_
lake &= land; land &= ~lake
sea = ~land & ~lake

# --- Farben (RGB) ----------------------------------------------------------------------------------------
def ramp(v, stops):
    xs = [s[0] for s in stops]; outc = np.zeros(v.shape + (3,), np.float32)
    for c in range(3): outc[..., c] = np.interp(v, xs, [s[1][c] for s in stops])
    return outc
es = cv2.GaussianBlur(ele, (0, 0), 1.6)
# Gezeichneter Look (Vorlage Akos: Wanderkarte): flache Farbstufen je Höhenschicht, Höhenlinien als Tuschelinien,
# Schummerung in drei Tönen statt weichem Verlauf.
STUFEN = [0, 80, 250, 500, 800, 1200, 1700, 2300, 2900]
FARBEN = [(247, 242, 220), (236, 236, 196), (220, 226, 170), (204, 212, 146), (222, 204, 132), (212, 180, 112), (196, 156, 100), (184, 150, 118), (214, 200, 188)]
band = np.digitize(es, STUFEN[1:]); col = np.array(FARBEN, np.float32)[band]
col = cv2.GaussianBlur(col, (0, 0), 0.8)
cell = 111200.0 / sx; z = 3.4
gx = cv2.Sobel(es, cv2.CV_32F, 1, 0, ksize=3) / (8 * cell) * z; gy = cv2.Sobel(es, cv2.CV_32F, 0, 1, ksize=3) / (8 * cell) * z
az, alt = math.radians(315), math.radians(45)
lx, ly, lz = math.sin(az) * math.cos(alt), -math.cos(az) * math.cos(alt), math.sin(alt)   # Bildkoordinaten: y nach unten
shade = (-gx * lx - gy * ly + lz) / np.sqrt(gx * gx + gy * gy + 1) / lz                  # 1.0 = ebenes Gelände
tone = np.select([shade < 0.62, shade < 0.86, shade > 1.12], [0.70, 0.86, 1.07], 1.0).astype(np.float32)
tone = cv2.GaussianBlur(cv2.medianBlur(tone, 5), (0, 0), 0.7)
col *= tone[..., None]
def linien(v, schritt):
    q = np.floor(v / schritt); m = np.zeros(v.shape, np.uint8)
    m[:, 1:] |= (q[:, 1:] != q[:, :-1]).astype(np.uint8); m[1:, :] |= (q[1:, :] != q[:-1, :]).astype(np.uint8); return m
fein = cv2.GaussianBlur(linien(es, 250).astype(np.float32), (0, 0), 0.6) * (es > 120)
dick = cv2.GaussianBlur(cv2.dilate(linien(es, 1000), np.ones((2, 2), np.uint8)).astype(np.float32), (0, 0), 0.6) * (es > 120)
al = np.clip(fein * 0.42 + dick * 0.5, 0, 0.75)[..., None]; col = col * (1 - al) + np.array((120, 84, 52), np.float32) * al
depth = cv2.GaussianBlur(np.clip(-ele, 0, 3000), (0, 0), 6)
seac = cv2.GaussianBlur(np.array([(190, 224, 232), (172, 212, 226), (154, 199, 219), (138, 186, 211)], np.float32)[np.digitize(depth, [45, 400, 1800])], (0, 0), 1.0)
dist_sea = cv2.distanceTransform(sea.astype(np.uint8), cv2.DIST_L2, 3)
seac += (np.clip(1 - dist_sea / 7.0, 0, 1) * 16)[..., None]                               # heller Saum an der Küste
img = np.where(sea[..., None], seac, col)
img[lake] = (150, 198, 224)
img = np.clip(img, 0, 255).astype(np.uint8)[..., ::-1].copy()                              # -> BGR

# Flüsse (Natural Earth), nur auf Land
S = 4
def P(r): return np.array([[int(round(v * (1 << S))) for v in px(x, y)] for x, y in r], np.int32)
riv = np.zeros((H, W), np.uint8)
d = json.loads((Path(o.ne) / "ne_10m_rivers_lake_centerlines.geojson").read_text(encoding="utf-8"))
for f in d["features"]:
    g = f.get("geometry") or {}
    for line in ([g["coordinates"]] if g.get("type") == "LineString" else g.get("coordinates", []) if g.get("type") == "MultiLineString" else []):
        if any(lon0 - 1 < x < lon1 + 1 and lat_bot - 1 < y < lat_top + 1 for x, y in line): cv2.polylines(riv, [P(line)], False, 255, 2, cv2.LINE_AA, S)
al = (riv.astype(np.float32) / 255 * land)[..., None]; img = (img * (1 - al) + np.array((224, 198, 150), np.float32) * al).astype(np.uint8)
# Küsten- und Uferlinie als dünne dunkle Kontur
for msk in ((~sea).astype(np.uint8), lake.astype(np.uint8)):
    cs, _ = cv2.findContours(msk, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    cv2.polylines(img, [c for c in cs if len(c) > 6], True, (52, 44, 38), 2, cv2.LINE_AA)
# Gradnetz-Kreuze auf dem Meer (je 1 Grad), wie auf einer gedruckten Karte
for lo_ in range(int(lon0), int(lon1) + 1):
    for la_ in range(int(lat_bot), int(lat_top) + 2):
        x_, y_ = map(int, px(lo_, la_))
        if 8 < x_ < W - 8 and 8 < y_ < H - 8 and sea[y_, x_] and dist_sea[y_, x_] > 14:
            cv2.line(img, (x_ - 7, y_), (x_ + 7, y_), (236, 222, 200), 1, cv2.LINE_AA); cv2.line(img, (x_, y_ - 7), (x_, y_ + 7), (236, 222, 200), 1, cv2.LINE_AA)

# Inselname längs der Insel (echte Schrift, Buchstaben einzeln auf einer Linie)
if o.insel:
    A, B = np.array(px(95.70, 5.10)), np.array(px(97.62, 3.44)); ang = -math.degrees(math.atan2(B[1] - A[1], B[0] - A[0]))
    font = ImageFont.truetype(o.font, 112); pil = Image.fromarray(img[..., ::-1]).convert("RGBA")
    for i, ch in enumerate(o.insel):
        c = A + (B - A) * (i / (len(o.insel) - 1)); bb = font.getbbox(ch)
        t = Image.new("RGBA", (bb[2] + 40, bb[3] + 40), (0, 0, 0, 0)); ImageDraw.Draw(t).text((20, 20), ch, font=font, fill=(58, 40, 30, 230), stroke_width=5, stroke_fill=(250, 246, 228, 190))
        t = t.rotate(ang, expand=True, resample=Image.BICUBIC); pil.alpha_composite(t, (int(c[0] - t.width / 2), int(c[1] - t.height / 2)))
    img = np.array(pil.convert("RGB"))[..., ::-1].copy()
cv2.imwrite(str(out / "topo.png"), img)

# --- Route ------------------------------------------------------------------------------------------------
s = Path(o.gpx).read_text(encoding="utf-8", errors="replace")
tp = [(float(la), float(lo), float(el)) for la, lo, el in re.findall(r'<trkpt lat="([-\d.]+)" lon="([-\d.]+)">\s*<ele>([-\d.]+)</ele>', s)]
if len(tp) < 100: sys.exit("GPX: zu wenige Punkte gelesen")
def hav(p, q):
    r = math.radians; h = math.sin(r(q[0] - p[0]) / 2) ** 2 + math.cos(r(p[0])) * math.cos(r(q[0])) * math.sin(r(q[1] - p[1]) / 2) ** 2
    return 2 * 6371.0 * math.asin(math.sqrt(h))
km = [0.0]
for i in range(1, len(tp)): km.append(km[-1] + hav(tp[i - 1], tp[i]))
el = np.array([t[2] for t in tp]); kk = 15; els = np.convolve(np.pad(el, kk, mode="edge"), np.ones(2 * kk + 1) / (2 * kk + 1), "valid")
route, last = [], None
for (la, lo, _), dkm, e in zip(tp, km, els):
    x, y = px(lo, la)
    if last is None or (x - last[0]) ** 2 + (y - last[1]) ** 2 > 0.12:
        route.append([round(x, 2), round(y, 2), round(dkm, 2), round(float(e))]); last = (x, y)
onland = sum(1 for r in route if land[int(r[1]), int(r[0])]) / len(route)
chk = img.copy()
cv2.polylines(chk, [np.array([[int(r[0] * 16), int(r[1] * 16)] for r in route], np.int32)], False, (40, 40, 220), 3, cv2.LINE_AA, 4)
WP = [("Kuala Lumpur", 3.139, 101.687), ("Banda Aceh", 5.551, 95.318), ("Bireuen", 5.203, 96.701), ("Takengon", 4.627, 96.843),
      ("Ketambe", 3.683, 97.650), ("Kutacane", 3.497, 97.807), ("Subulussalam", 2.643, 97.999), ("Barus", 2.011, 98.399),
      ("Sibolga", 1.742, 98.779), ("Samosir", 2.672, 98.857), ("Medan", 3.590, 98.674)]
wps = []
for nme, la, lo in WP:
    j = min(range(len(tp)), key=lambda i: (tp[i][0] - la) ** 2 + (tp[i][1] - lo) ** 2); dist = hav(tp[j], (la, lo)); x, y = px(lo, la)
    w = {"name": nme, "lat": la, "lon": lo, "x": round(x, 1), "y": round(y, 1), "route_km": round(km[j], 1), "abstand_km": round(dist, 1)}
    if nme != "Kuala Lumpur" and dist < 15: w["x"], w["y"] = [round(v, 1) for v in px(tp[j][1], tp[j][0])]
    wps.append(w); cv2.circle(chk, (int(w["x"]), int(w["y"])), 8, (0, 0, 0), 2, cv2.LINE_AA)
cv2.imwrite(str(out / "topo_route.jpg"), chk, [cv2.IMWRITE_JPEG_QUALITY, 88])

# --- Streuobjekte für die Animation: Palmen (Tiefland), Wellen (offenes Meer), Gipfel -------------------------
rmask = np.zeros((H, W), np.uint8)
cv2.polylines(rmask, [np.array([[int(r[0]), int(r[1])] for r in route], np.int32)], False, 255, 9)
dist_land = cv2.distanceTransform(land.astype(np.uint8), cv2.DIST_L2, 3)
palmen, wellen = [], []
for gy_ in range(10, H - 6, 30):
    for gx_ in range(8, W - 8, 30):
        x, y = gx_ + rng.integers(-11, 12), gy_ + rng.integers(-11, 12)
        if not (0 <= x < W and 0 <= y < H): continue
        if land[y, x] and ele[y, x] < 70 and dist_land[y, x] > 3 and not rmask[y, x] and rng.random() < 0.42:
            palmen.append([int(x), int(y), round(float(rng.random() * 6.28), 2), round(float(0.8 + rng.random() * 0.5), 2)])
for gy_ in range(14, H - 10, 44):
    for gx_ in range(14, W - 14, 52):
        x, y = gx_ + rng.integers(-18, 19), gy_ + rng.integers(-14, 15)
        if 0 <= x < W and 0 <= y < H and sea[y, x] and dist_sea[y, x] > 9 and rng.random() < 0.7:
            wellen.append([int(x), int(y), round(float(rng.random() * 6.28), 2)])
GIPFEL = [("Seulawah Agam", 5.448, 95.658), ("Peuet Sague", 4.914, 96.329), ("Burni Telong", 4.769, 96.821), ("Gunung Leuser", 3.757, 97.173),
          ("Sibayak", 3.239, 98.504), ("Sinabung", 3.170, 98.392), ("Pusuk Buhit", 2.607, 98.657)]
gipfel = [{"name": n_, "x": round(px(lo, la)[0], 1), "y": round(px(lo, la)[1], 1), "hoehe": int(ele[int(px(lo, la)[1]), int(px(lo, la)[0])])} for n_, la, lo in GIPFEL]
(out / "karte.json").write_text(json.dumps({"size": [W, H], "lon": [lon0, lon1], "lat": [round(lat_bot, 4), round(lat_top, 4)], "latmid": o.latmid,
    "px_per_deg": sx, "km_per_px": round(111.2 / sx, 3), "route_km": round(km[-1], 1), "route_punkte": len(route), "route_auf_land": round(onland, 4),
    "wegpunkte": wps, "gipfel": gipfel, "palmen": palmen, "wellen": wellen, "route": route}, ensure_ascii=False), encoding="utf-8")
print(f"{W}x{H}, lat {lat_bot:.2f}..{lat_top:.2f}, {111.2/sx:.2f} km/px, Höhe {ele.min():.0f}..{ele.max():.0f} m, Seen {int(lake.sum())} px")
print(f"Route {km[-1]:.0f} km, {len(route)} Punkte, auf Land {onland:.1%}; Palmen {len(palmen)}, Wellen {len(wellen)}, Gipfel {[(g['name'], g['hoehe']) for g in gipfel]}")
