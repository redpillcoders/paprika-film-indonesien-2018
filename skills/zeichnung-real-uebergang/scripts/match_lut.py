#!/usr/bin/env python3
"""Shot-Match als .cube: gleicht die Farbstatistik eines Bildes (z. B. gezeichnete Platte) an ein Zielbild an
(Reinhard-Transfer in Lab: Mittelwert und Streuung je Kanal), mit Stärke 0..1. Für ffmpeg lut3d und DaVinci Resolve.
Aufruf: python3 -I scripts/match_lut.py <quelle.png> <ziel.png> <ausgabe.cube> [--strength 0.75] [--size 33]
Ausgabe: Delta E (CIE76, Mittel) zwischen Quelle und Ziel vorher und nachher."""
import argparse, sys
from pathlib import Path
import numpy as np, cv2

a = argparse.ArgumentParser(); a.add_argument("src"); a.add_argument("dst"); a.add_argument("out")
a.add_argument("--strength", type=float, default=0.75); a.add_argument("--size", type=int, default=33); o = a.parse_args()
def lab(img_rgb01): return cv2.cvtColor(img_rgb01.astype(np.float32), cv2.COLOR_RGB2LAB)
def rgb(l): return cv2.cvtColor(l.astype(np.float32), cv2.COLOR_LAB2RGB)
def load(p):
    img = cv2.imread(p)
    if img is None: sys.exit(f"Bild nicht lesbar: {p}")
    return img[:, :, ::-1] / 255.0
if not 0 <= o.strength <= 1: sys.exit("--strength muss zwischen 0 und 1 liegen")
src = load(o.src); dst = load(o.dst)
dst = cv2.resize(dst, (src.shape[1], src.shape[0]))
ls, ld = lab(src).reshape(-1, 3), lab(dst).reshape(-1, 3)
ms, ss, md, sd = ls.mean(0), ls.std(0) + 1e-6, ld.mean(0), ld.std(0)
def transfer(rgb01):
    l = lab(rgb01).reshape(-1, 3); t = (l - ms) / ss * sd + md
    return np.clip(rgb((l + o.strength * (t - l)).reshape(rgb01.shape)), 0, 1)
S = o.size; g = np.linspace(0, 1, S); B, G, R = np.meshgrid(g, g, g, indexing="ij")
grid = np.stack([R.ravel(), G.ravel(), B.ravel()], 1).reshape(-1, 1, 3)
vals = transfer(grid).reshape(-1, 3)
Path(o.out).write_text("\n".join([f'TITLE "Shot-Match {Path(o.src).stem} -> {Path(o.dst).stem} {o.strength}"', f"LUT_3D_SIZE {S}",
                                  "DOMAIN_MIN 0.0 0.0 0.0", "DOMAIN_MAX 1.0 1.0 1.0"] + [f"{v[0]:.6f} {v[1]:.6f} {v[2]:.6f}" for v in vals]) + "\n")
de = lambda x: float(np.linalg.norm(lab(x).reshape(-1, 3).mean(0) - ld.mean(0)))
print(f"{o.out}: Delta E der Mittelfarbe vorher {de(src):.1f}, nachher {de(transfer(src)):.1f} (Stärke {o.strength})")
