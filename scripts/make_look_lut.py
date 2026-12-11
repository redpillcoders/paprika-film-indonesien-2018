#!/usr/bin/env python3
"""Backt eine ffmpeg-Filterkette (Rec.709 → Look) in eine .cube-LUT (33³) für DaVinci Resolve und ffmpeg lut3d.
Aufruf: python3 -I scripts/make_look_lut.py <ausgabe.cube> --chain "<ffmpeg-Filterkette>" [--title "Name"]
Nur pixelweise Filter (eq, colorbalance, curves, huesaturation, lut3d …) – keine räumlichen (Korn, Vignette, Blur).
Verfahren: Hald-CLUT Level 8 (64³) durch die Kette schicken, trilinear auf 33³ abtasten, als .cube schreiben."""
import argparse, subprocess, sys, tempfile
from pathlib import Path
import numpy as np, cv2

a = argparse.ArgumentParser(); a.add_argument("out"); a.add_argument("--chain", required=True); a.add_argument("--title", default="Look")
a.add_argument("--size", type=int, default=33); o = a.parse_args()
tmp = Path(tempfile.mkdtemp()); src, dst = tmp / "id.png", tmp / "look.png"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "haldclutsrc=level=8", "-frames:v", "1", "-pix_fmt", "rgb48be", str(src)], check=True)
r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vf", f"format=gbrpf32le,{o.chain},format=rgb48be", "-frames:v", "1", str(dst)],
                   capture_output=True, text=True)
if r.returncode: sys.exit(f"Filterkette ungültig (nur pixelweise Filter erlaubt): {r.stderr.strip()[-400:]}")
img = cv2.imread(str(dst), cv2.IMREAD_UNCHANGED)[:, :, ::-1].astype(np.float64) / 65535.0   # BGR→RGB, 0..1
N = 64; lut = img.reshape(-1, 3).reshape(N, N, N, 3)   # Hald-Reihenfolge: Index = r + g·N + b·N² → lut[b, g, r]
def sample(r, g, b):   # trilinear in lut[b,g,r], Koordinaten 0..1
    x, y, z = r * (N - 1), g * (N - 1), b * (N - 1); x0, y0, z0 = [np.clip(np.floor(v).astype(int), 0, N - 2) for v in (x, y, z)]
    fx, fy, fz = x - x0, y - y0, z - z0; out = 0
    for dz in (0, 1):
        for dy in (0, 1):
            for dx in (0, 1):
                w = (fx if dx else 1 - fx) * (fy if dy else 1 - fy) * (fz if dz else 1 - fz)
                out = out + w[..., None] * lut[z0 + dz, y0 + dy, x0 + dx]
    return out
S = o.size; g = np.linspace(0, 1, S); B, G, R = np.meshgrid(g, g, g, indexing="ij")
vals = np.clip(sample(R.ravel(), G.ravel(), B.ravel()), 0, 1)   # Reihenfolge r am schnellsten (cube-Standard)
lines = [f'TITLE "{o.title}"', f"# Kette: {o.chain}", f"LUT_3D_SIZE {S}", "DOMAIN_MIN 0.0 0.0 0.0", "DOMAIN_MAX 1.0 1.0 1.0"]
lines += [f"{v[0]:.6f} {v[1]:.6f} {v[2]:.6f}" for v in vals]
Path(o.out).write_text("\n".join(lines) + "\n")
ident = np.stack([R.ravel(), G.ravel(), B.ravel()], 1)
print(f"{o.out}: {S}³, mittlere Änderung {np.abs(vals - ident).mean():.4f}, max {np.abs(vals - ident).max():.3f}")
