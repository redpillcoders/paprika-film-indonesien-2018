#!/usr/bin/env python3
"""Prüft eine Beat-Liste (Markdown-Tabelle) für animierte Dokus. Exit 0 ohne Befund, 1 mit Befund.
Spalten: | # | Kapitel | Zeit | Träger | Bild | Quelle | VO / O-Ton | Bewegung | Ton |
Zeit als mm:ss–mm:ss. Aufruf: check_beats.py storyboard.md [--max-wps 2.2] [--anim-max 0.40] [--teil]
Herkunft: eigener Skill animated-doc-story (2026-11), nach Rechnerwechsel ins Projekt übernommen."""
import re, sys, argparse
a = argparse.ArgumentParser(); a.add_argument("file"); a.add_argument("--max-wps", type=float, default=2.2)
a.add_argument("--anim-max", type=float, default=0.40)
a.add_argument("--teil", action="store_true", help="Teilstück: Animationsanteil nur melden, Grenze gilt für den ganzen Film"); o = a.parse_args()
rows = []
for line in open(o.file, encoding="utf-8"):
    if not line.startswith("|") or re.match(r"^\|\s*(#|-)", line): continue
    c = [x.strip() for x in line.strip().strip("|").split("|")]
    if len(c) >= 9: rows.append(c[:9])
def sec(t):
    m, s = t.split(":"); return int(m) * 60 + float(s)
bad, tot, anim, silences, prev = [], 0.0, 0.0, 0, None
for c in rows:
    n, kap, zeit, tr, bild, quelle, vo, beweg, ton = c
    m = re.match(r"(\d+:\d+(?:\.\d+)?)\s*[–-]\s*(\d+:\d+(?:\.\d+)?)", zeit)
    if not m: bad.append(f"#{n}: Zeit unlesbar '{zeit}'"); continue
    d = sec(m.group(2)) - sec(m.group(1)); tot += d
    if d <= 0: bad.append(f"#{n}: Dauer ≤ 0")
    if d > 14: bad.append(f"#{n}: Takt {d:.0f}s > 14s ohne Bildwechsel")
    if tr not in ("R", "R+VO", "A", "O-Ton", "Karte", "Schwarz"): bad.append(f"#{n}: Träger '{tr}' unbekannt")
    if tr == "A":
        anim += d
        if not re.search(r"\b(il|fig)-\w", quelle): bad.append(f"#{n}: A ohne Shot-ID (il-/fig-)")
    if tr in ("R", "R+VO", "O-Ton") and not re.search(r"(DJI|DSC|PANO|IMG|\.MOV|\.NEF|\.jpg|\.png|\.mp4|zu beschaffen)", quelle, re.I):
        if "FRAGE" not in quelle: bad.append(f"#{n}: Realaufnahme ohne Datei in Quelle")
    if tr == "O-Ton" and vo and not vo.startswith("O-Ton"): bad.append(f"#{n}: VO über O-Ton (Regel 6)")
    words = len(re.findall(r"\w+", re.sub(r"\[.*?\]", "", vo))) if tr != "O-Ton" else 0
    if d and words / d > o.max_wps: bad.append(f"#{n}: VO {words/d:.1f} W/s > {o.max_wps}")
    silences += len(re.findall(r"\[Stille", vo))
    if prev and bild and bild.lower() == prev.lower(): bad.append(f"#{n}: gleiches Bild wie Vortakt")
    prev = bild
if rows and tot:
    share = anim / tot
    if share > o.anim_max and not o.teil: bad.append(f"Animation {share:.0%} > {o.anim_max:.0%}")
    first15 = [c for c in rows if sec(re.match(r"(\d+:\d+(?:\.\d+)?)", c[2]).group(1)) < 15]
    if not any("?" in c[6] or "FRAGE-DES-FILMS" in c[6] for c in first15): bad.append("Keine Frage in den ersten 15 s")
    if silences < 3: bad.append(f"nur {silences} bewusste Stillen (< 3)")
    print(f"{len(rows)} Takte, {tot/60:.1f} min, Animation {anim/tot:.0%}, Stillen {silences}")
else: bad.append("keine Takte gefunden")
for b in bad: print("BEFUND", b)
sys.exit(1 if bad else 0)
