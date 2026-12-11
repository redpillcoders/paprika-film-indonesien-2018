#!/usr/bin/env python3
"""Prüft alle Quellen im Drehbuch: Datei vorhanden, Clip-Bereich @von-bis innerhalb der tatsächlich lesbaren Länge
(gezählte Bilder, nicht Container-Dauer – abgeschnittene Downloads melden eine falsche Dauer).
Aufruf: python3 -I scripts/check_sources.py [projektordner]   Exit 0 ohne Befund, 1 mit Befund."""
import re, subprocess, sys
from pathlib import Path

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
text = (root / "06_storyboard/drehbuch.md").read_text(encoding="utf-8")
bad, n = [], 0
def real_len(p):
    q = lambda *e: subprocess.run(["ffprobe", "-v", "error", *e, "-of", "default=nw=1:nk=1", str(p)], capture_output=True, text=True).stdout.split()
    num, den = q("-select_streams", "v:0", "-show_entries", "stream=r_frame_rate")[0].split("/")
    return int(q("-select_streams", "v:0", "-count_packets", "-show_entries", "stream=nb_read_packets")[0]) / (float(num) / float(den))
for m in re.finditer(r"(?m)^### (\S+) .*\n- Quelle: (.*)$", text):
    nr, q = m.group(1), m.group(2)
    for v in re.finditer(r"(\S+\.mp4)@([\d.]+)-([\d.]+)", q):
        n += 1; p = root / v.group(1)
        if not p.exists(): bad.append(f"{nr}: fehlt {v.group(1)}"); continue
        L = real_len(p)
        if float(v.group(3)) > L + 0.01: bad.append(f"{nr}: {p.name} bis {v.group(3)} s, lesbar nur {L:.1f} s")
    for f in re.finditer(r"(\S+\.(?:jpg|png|mp4))(?!@)", q):
        if "@" in q[f.end():f.end() + 1] or f.group(1).startswith("("): continue
        n += 1
        if not (root / f.group(1)).exists(): bad.append(f"{nr}: fehlt {f.group(1)}")
print(f"{n} Quellen geprüft, {len(bad)} Befund(e)")
for b in bad: print("BEFUND", b)
sys.exit(1 if bad else 0)
