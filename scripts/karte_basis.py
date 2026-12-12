#!/usr/bin/env python3
"""Geografisch korrekte Grundkarte Nordsumatra / Straße von Malakka (Web-Mercator) aus Natural Earth 10m
und Projektion der GPX-Route in Pixelkoordinaten. Die Grundkarte ist Vorlage für die Nachzeichnung
(Bildmodell) und Maßstab für die Deckungsprüfung; Route, Pins und Schrift werden später darüber gezeichnet.
Aufruf: python3 -I scripts/karte_basis.py <ne_ordner> <route.gpx> <out_ordner> [--size 2816x1584]
Ausgabe: basis.png (Land/See/Flüsse, ohne Route, ohne Schrift), basis_route.jpg (Kontrolle),
         karte.json (Ausschnitt, Größe, Route in Pixeln mit km und Höhe, Wegpunkte).
Natural Earth ist gemeinfrei (public domain)."""
import argparse, json, math, re, sys
from pathlib import Path
import cv2, numpy as np

a = argparse.ArgumentParser(); a.add_argument("ne"); a.add_argument("gpx"); a.add_argument("out")
a.add_argument("--size", default="2816x1584"); a.add_argument("--lon", default="94.0,103.0"); a.add_argument("--latmid", type=float, default=3.63)
o = a.parse_args()
W, H = map(int, o.size.split("x")); lon0, lon1 = map(float, o.lon.split(","))
merc = lambda lat: math.degrees(math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)))
sx = W / (lon1 - lon0); ymid = merc(o.latmid)
def px(lon, lat): return ((lon - lon0) * sx, H / 2 - (merc(lat) - ymid) * sx)
inv = lambda y: math.degrees(2 * math.atan(math.exp(math.radians(ymid + (H / 2 - y) / sx))) - math.pi / 2)
lat_top, lat_bot = inv(0), inv(H)
out = Path(o.out); out.mkdir(parents=True, exist_ok=True)

def rings(name, kinds):
    d = json.loads((Path(o.ne) / name).read_text(encoding="utf-8"))
    for f in d["features"]:
        g = f.get("geometry") or {}
        if g.get("type") not in kinds: continue
        cs = g["coordinates"]
        parts = {"Polygon": [cs], "MultiPolygon": cs, "LineString": [[cs]], "MultiLineString": [[c] for c in cs]}[g["type"]]
        for poly in parts:
            keep = [r for r in poly if any(lon0 - 1 < x < lon1 + 1 and lat_bot - 1 < y < lat_top + 1 for x, y in r)]
            if keep: yield f["properties"], poly
S = 4  # Subpixel-Schiebung für cv2
def P(r): return np.array([[int(round(v * (1 << S))) for v in px(x, y)] for x, y in r], np.int32)

SEA, LAND, LAKE, RIV, HILL = (214, 190, 150), (170, 214, 200), (226, 170, 110), (226, 170, 110), (120, 170, 150)  # BGR
img = np.full((H, W, 3), SEA, np.uint8)
for nm in ("ne_10m_land.geojson", "ne_10m_minor_islands.geojson"):
    for _, poly in rings(nm, ("Polygon", "MultiPolygon")):
        cv2.fillPoly(img, [P(poly[0])], LAND, cv2.LINE_AA, S)
        for hole in poly[1:]: cv2.fillPoly(img, [P(hole)], SEA, cv2.LINE_AA, S)
lakes = []
for pr, poly in rings("ne_10m_lakes.geojson", ("Polygon", "MultiPolygon")):
    lakes.append(pr.get("name"))
    cv2.fillPoly(img, [P(poly[0])], LAKE, cv2.LINE_AA, S)
    for hole in poly[1:]: cv2.fillPoly(img, [P(hole)], LAND, cv2.LINE_AA, S)
for pr, poly in rings("ne_10m_rivers_lake_centerlines.geojson", ("LineString", "MultiLineString")):
    cv2.polylines(img, [P(poly[0])], False, RIV, 3, cv2.LINE_AA, S)

# Route
s = Path(o.gpx).read_text(encoding="utf-8", errors="replace")
tp = [(float(la), float(lo), float(el)) for la, lo, el in re.findall(r'<trkpt lat="([-\d.]+)" lon="([-\d.]+)">\s*<ele>([-\d.]+)</ele>', s)]
if len(tp) < 100: sys.exit("GPX: zu wenige Punkte gelesen")
def hav(p, q):
    r = math.radians; h = math.sin(r(q[0] - p[0]) / 2) ** 2 + math.cos(r(p[0])) * math.cos(r(q[0])) * math.sin(r(q[1] - p[1]) / 2) ** 2
    return 2 * 6371.0 * math.asin(math.sqrt(h))
km = [0.0]
for i in range(1, len(tp)): km.append(km[-1] + hav(tp[i - 1], tp[i]))
# Höhe glätten (ca. 300 m Fenster) für realistische Höhenmeter
el = np.array([t[2] for t in tp]); k = 15; els = np.convolve(np.pad(el, k, mode="edge"), np.ones(2 * k + 1) / (2 * k + 1), "valid")
hm = float(np.clip(np.diff(els), 0, None).sum())
# Hochland-Hinweis: Routenabschnitte über 700 m als weiche Hügelzone (nur Vorlage für das Bildmodell)
hill = np.zeros((H, W), np.uint8)
for i in range(0, len(tp), 20):
    if els[i] > 700:
        x, y = px(tp[i][1], tp[i][0]); cv2.circle(hill, (int(x), int(y)), int(0.22 * sx), 255, -1)
hill = cv2.GaussianBlur(hill, (0, 0), 0.12 * sx)
land_mask = np.all(img == np.array(LAND, np.uint8), axis=2)
m = (hill.astype(np.float32) / 255 * 0.8)[..., None] * land_mask[..., None]
img = (img * (1 - m) + np.array(HILL, np.float32) * m).astype(np.uint8)
cv2.imwrite(str(out / "basis.png"), img)

# ausdünnen auf ~0,35 px Abstand
route, last = [], None
for (la, lo, _), d, e in zip(tp, km, els):
    x, y = px(lo, la)
    if last is None or (x - last[0]) ** 2 + (y - last[1]) ** 2 > 0.12:
        route.append([round(x, 2), round(y, 2), round(d, 2), round(float(e))]); last = (x, y)
chk = img.copy()
cv2.polylines(chk, [np.array([[int(r[0] * 16), int(r[1] * 16)] for r in route], np.int32)], False, (40, 40, 220), 4, cv2.LINE_AA, 4)
# Anteil der Routenpunkte auf Land (Deckung Küstenlinie/Route)
onland = sum(1 for r in route if 0 <= int(r[1]) < H and 0 <= int(r[0]) < W and land_mask[int(r[1]), int(r[0])]) / len(route)
WP = [("Kuala Lumpur", 3.139, 101.687), ("Banda Aceh", 5.551, 95.318), ("Bireuen", 5.203, 96.701), ("Takengon", 4.627, 96.843),
      ("Ketambe", 3.683, 97.650), ("Kutacane", 3.497, 97.807), ("Subulussalam", 2.643, 97.999), ("Barus", 2.011, 98.399),
      ("Sibolga", 1.742, 98.779), ("Samosir", 2.672, 98.857), ("Medan", 3.590, 98.674)]
wps = []
for n, la, lo in WP:
    j = min(range(len(tp)), key=lambda i: (tp[i][0] - la) ** 2 + (tp[i][1] - lo) ** 2)
    dist = hav(tp[j], (la, lo)); x, y = px(lo, la)
    w = {"name": n, "lat": la, "lon": lo, "x": round(x, 1), "y": round(y, 1), "route_km": round(km[j], 1), "abstand_km": round(dist, 1)}
    if n != "Kuala Lumpur" and dist < 15:  # Pin auf die Route setzen
        w["x"], w["y"] = [round(v, 1) for v in px(tp[j][1], tp[j][0])]
    wps.append(w); cv2.circle(chk, (int(w["x"]), int(w["y"])), 9, (0, 0, 0), 2, cv2.LINE_AA)
    cv2.putText(chk, n, (int(w["x"]) + 12, int(w["y"]) - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2, cv2.LINE_AA)
cv2.imwrite(str(out / "basis_route.jpg"), chk, [cv2.IMWRITE_JPEG_QUALITY, 88])
(out / "karte.json").write_text(json.dumps({"size": [W, H], "lon": [lon0, lon1], "lat": [round(lat_bot, 4), round(lat_top, 4)], "latmid": o.latmid,
    "px_per_deg": sx, "km_per_px": round(111.2 / sx, 3), "route_km": round(km[-1], 1), "route_hm": round(hm), "route_punkte": len(route),
    "route_auf_land": round(onland, 4), "wegpunkte": wps, "route": route}, ensure_ascii=False), encoding="utf-8")
print(f"{W}x{H}, lat {lat_bot:.2f}..{lat_top:.2f}, {111.2/sx:.2f} km/px, Route {km[-1]:.0f} km, {hm:.0f} hm (geglättet), {len(route)} Punkte, auf Land {onland:.1%}")
print("Seen im Ausschnitt:", [l for l in lakes if l])
for w in wps: print(f"  {w['name']:<13} Route-km {w['route_km']:>7}  Abstand zur Route {w['abstand_km']} km")
