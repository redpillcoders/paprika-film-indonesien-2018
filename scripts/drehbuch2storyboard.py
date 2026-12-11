#!/usr/bin/env python3
"""Erzeugt 06_storyboard/storyboard.md und clipliste.md aus 06_storyboard/drehbuch.md (einzige Quelle).
Szenenformat im Drehbuch:
  ## Kapitel …                      (Kapitelname)
  ### <nr> · <sek>s · <Träger> · <Titel>
  - Quelle: … / - Zu sehen: … / - Bewegung: … / - Ton: … / - VO: …
Aufruf: python3 -I scripts/drehbuch2storyboard.py [projektordner]
Danach prüfen: python3 -I scripts/check_beats.py 06_storyboard/storyboard.md und python3 -I scripts/check_sources.py"""
import re, sys
from pathlib import Path

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
src = (root / "06_storyboard/drehbuch.md").read_text(encoding="utf-8").splitlines()
scenes, kap, cur = [], "", None
for line in src:
    if line.startswith("## "):
        kap = re.sub(r"^Kapitel \d+ – ", "", line[3:].strip())
    m = re.match(r"^### (\S+) · (\d+(?:\.\d+)?)s · (\S+) · (.+)$", line)
    if m:
        cur = {"nr": m.group(1), "dur": float(m.group(2)), "tr": m.group(3), "titel": m.group(4), "kap": kap}; scenes.append(cur); continue
    f = re.match(r"^- (Quelle|Zu sehen|Bewegung|Ton|VO): (.*)$", line)
    if f and cur is not None:
        cur[f.group(1)] = f.group(2).replace("|", "/")

def mmss(t): return f"{int(t // 60)}:{t % 60:04.1f}".replace(".0", "") if t % 1 else f"{int(t // 60)}:{int(t % 60):02d}"

missing = [s["nr"] for s in scenes for k in ("Quelle", "Zu sehen", "Bewegung", "Ton", "VO") if k not in s]
if missing: sys.exit(f"Szenen ohne Pflichtfeld: {sorted(set(missing))}")
t = 0.0; rows = []; clips = []
for s in scenes:
    a, b = t, t + s["dur"]; t = b
    vo = re.sub(r"\s*\((?:A-\d+(?:, A-\d+)*|Erzählfrage)\)", "", s["VO"]).strip()
    rows.append(f"| {s['nr']} | {s['kap']} | {mmss(a)}–{mmss(b)} | {s['tr']} | {s['Zu sehen']} | {s['Quelle']} | {vo} | {s['Bewegung']} | {s['Ton']} |")
    if s["tr"] == "A":
        clips.append(f"| {s['nr']} | {s['Quelle']} | {s['dur']:.0f} s | {s['Zu sehen']} | {s['Bewegung']} | {'neu' if '[neu]' in s['Quelle'] else 'vorhanden/prüfen'} |")
anim = sum(s["dur"] for s in scenes if s["tr"] == "A")
head = ("# Storyboard – Indonesien 2018 (erzeugt aus drehbuch.md, nicht von Hand ändern)\n"
        f"Laufzeit {mmss(t)} · {len(scenes)} Takte · Animation {anim / t:.0%} ({mmss(anim)})\n\n"
        "| # | Kapitel | Zeit | Träger | Bild | Quelle | VO / O-Ton | Bewegung | Ton |\n|---|---|---|---|---|---|---|---|---|\n")
(root / "06_storyboard/storyboard.md").write_text(head + "\n".join(rows) + "\n", encoding="utf-8")
neu = sum(1 for c in clips if c.endswith("| neu |"))
(root / "06_storyboard/clipliste.md").write_text(
    "# Clipliste gezeichnete Einstellungen (erzeugt aus drehbuch.md)\n"
    f"{len(clips)} Clips, davon {neu} neu zu zeichnen. Regel: Standbild zuerst (AIV-010), eine Handlung je Clip (AIV-011), Kling 5 s, Nutzlänge im Schnitt.\n\n"
    "| # | Einstellung | Länge im Film | Zu sehen (Startbild) | Handlung im Clip | Status |\n|---|---|---|---|---|---|\n" + "\n".join(clips) + "\n", encoding="utf-8")
print(f"{len(scenes)} Takte, {mmss(t)}, Animation {anim / t:.0%}, Clips {len(clips)} (neu {neu})")
