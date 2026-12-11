#!/usr/bin/env python3
"""Richtet eine gezeichnete Übergangsplatte deckungsgleich auf das echte Startbild aus (für Überblendung Zeichnung→Real).
Aufruf: python3 -I scripts/align_plate.py <echt.png> <gezeichnet.png> <ausgabe.png> [--check vergleich.jpg]
Verfahren: Größe angleichen, ECC-Homographie auf Kantenbildern (robust gegen Stilunterschied), Fallback ORB+RANSAC.
Gibt die Kantendeckung vorher/nachher aus (Anteil echter Kanten, die innerhalb von 3 px eine gezeichnete Kante haben).
Ziel: gesamt ≥ 0,60 und schwächste Rasterzelle ≥ 0,45; darunter ist die Platte für eine Überblendung zu ungenau (neuer Take statt Überblendung)."""
import sys, argparse, cv2, numpy as np

a = argparse.ArgumentParser(); a.add_argument("real"); a.add_argument("drawn"); a.add_argument("out"); a.add_argument("--check")
o = a.parse_args()
def load(p):
    img = cv2.imread(p)
    if img is None: sys.exit(f"Bild nicht lesbar: {p}")
    return img
real = load(o.real); h, w = real.shape[:2]
drawn = cv2.resize(load(o.drawn), (w, h), interpolation=cv2.INTER_AREA)

def edges(img):
    g = cv2.GaussianBlur(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), (5, 5), 0)
    return cv2.Canny(g, 40, 120)

def cover(r, d, grid=3):
    """Gesamtdeckung und schwächste Zelle eines 3×3-Rasters (ein dominanter Bereich wie ein Zaun darf Fehler woanders nicht verdecken)."""
    er, ed = edges(r), cv2.dilate(edges(d), np.ones((7, 7), np.uint8)); H_, W_ = er.shape; cells = []
    for i in range(grid):
        for j in range(grid):
            c = (slice(i * H_ // grid, (i + 1) * H_ // grid), slice(j * W_ // grid, (j + 1) * W_ // grid)); n = np.count_nonzero(er[c])
            if n > 0.002 * er[c].size: cells.append(np.count_nonzero(er[c] & ed[c]) / n)
    n = np.count_nonzero(er); return (np.count_nonzero(er & ed) / n if n else 0.0), (min(cells) if cells else 0.0)

def soft(e):
    return cv2.GaussianBlur(e.astype(np.float32) / 255.0, (0, 0), 4)

before = cover(real, drawn)
H = np.eye(3, dtype=np.float32); method = "ecc"
try:
    for scale in (0.25, 0.5, 1.0):  # grob → fein
        s = cv2.resize(soft(edges(real)), None, fx=scale, fy=scale); t = cv2.resize(soft(edges(drawn)), None, fx=scale, fy=scale)
        S = np.diag([scale, scale, 1]).astype(np.float32); Hs = S @ H @ np.linalg.inv(S)
        _, Hs = cv2.findTransformECC(s, t, Hs.astype(np.float32), cv2.MOTION_HOMOGRAPHY,
                                     (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6), None, 5)
        H = np.linalg.inv(S) @ Hs @ S
except cv2.error:   # ECC konvergiert nicht (z. B. sehr verschiedene Bilder): Merkmalsabgleich
    method = "orb"
    orb = cv2.ORB_create(4000)
    k1, d1 = orb.detectAndCompute(cv2.cvtColor(real, cv2.COLOR_BGR2GRAY), None)
    k2, d2 = orb.detectAndCompute(cv2.cvtColor(drawn, cv2.COLOR_BGR2GRAY), None)
    if d1 is None or d2 is None: sys.exit("Ausrichtung unmöglich: keine Bildmerkmale gefunden")
    m = sorted(cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(d1, d2), key=lambda x: x.distance)[:400]
    if len(m) < 8: sys.exit("Ausrichtung unmöglich: zu wenige gemeinsame Merkmale – Platte passt nicht zum Realbild")
    H, _ = cv2.findHomography(np.float32([k1[x.queryIdx].pt for x in m]), np.float32([k2[x.trainIdx].pt for x in m]), cv2.RANSAC, 4.0)
aligned = cv2.warpPerspective(drawn, H.astype(np.float64), (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
after = cover(real, aligned)
cv2.imwrite(o.out, aligned)
if o.check:
    ov = cv2.addWeighted(real, 0.5, aligned, 0.5, 0)
    cv2.imwrite(o.check, np.vstack([np.hstack([real, aligned]), np.hstack([ov, cv2.cvtColor(np.maximum(edges(real), edges(aligned)//2), cv2.COLOR_GRAY2BGR)])]))
ok = after[0] >= 0.60 and after[1] >= 0.45
print(f"Methode {method}, Kantendeckung gesamt/schwächste Zelle vorher {before[0]:.2f}/{before[1]:.2f}, nachher {after[0]:.2f}/{after[1]:.2f} -> {'OK' if ok else 'ZU UNGENAU'}")
sys.exit(0 if ok else 1)
