#!/usr/bin/env python3
"""Erzeugt die kompletten Medienlisten des Google-Fotos-Albums (alle Videos und Fotos) fürs Repo.
Quellen: 05_proxies/album_index.json (aus album_fetch.py, nicht im Repo), Proxies in 05_proxies/album/,
05_proxies/szenenkatalog.md (Inhalt/Eignung), 06_storyboard/drehbuch.md (Verwendung).
Ausgabe: 05_proxies/medienliste_videos.md, 05_proxies/medienliste_fotos.md, 05_proxies/medienliste.csv
Aufruf: python3 -I scripts/medienliste.py [projektordner]"""
import csv, json, re, subprocess, sys
from collections import defaultdict
from pathlib import Path

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
idx_file = root / "05_proxies/album_index.json"
if not idx_file.exists(): sys.exit("05_proxies/album_index.json fehlt – zuerst album_fetch.py --index ausführen")
idx = json.loads(idx_file.read_text(encoding="utf-8"))
album = root / "05_proxies/album"
katalog = (root / "05_proxies/szenenkatalog.md").read_text(encoding="utf-8") if (root / "05_proxies/szenenkatalog.md").exists() else ""
drehbuch = (root / "06_storyboard/drehbuch.md").read_text(encoding="utf-8")

# Verwendung im Drehbuch: Szenennummer je Datei
used = defaultdict(list)
for m in re.finditer(r"(?m)^### (\S+) .*\n- Quelle: (.*)$", drehbuch):
    for f in re.findall(r"(\d{8}_\d{6})", m.group(2)): used[f].append(m.group(1))
# Katalogzeilen Videos: | Datei | Dauer | Ort | Art | Inhalt | Beste Stelle | Fremde | Akos | Eignung |
kat = {}
for line in katalog.splitlines():
    c = [x.strip() for x in line.strip().strip("|").split("|")]
    if len(c) >= 9 and re.fullmatch(r"\d{8}_\d{6}", c[0]): kat[c[0]] = c
# Katalog Fotos je Tag: | Datum | Anzahl | Ort | Motive | Personen |
tag = {}
for line in katalog.split("## 2.")[-1].splitlines() if "## 2." in katalog else []:
    c = [x.strip() for x in line.strip().strip("|").split("|")]
    m = re.fullmatch(r"(\d{2})\.(\d{2})\.(?:–(\d{2})\.(\d{2})\.)?", c[0]) if c else None
    if m and len(c) >= 3:
        d0 = int(m.group(1)); d1 = int(m.group(3) or d0); mo = m.group(2)
        for d in range(d0, d1 + 1): tag[f"2018{mo}{d:02d}"] = c[2]

def probe(p):
    q = lambda *e: subprocess.run(["ffprobe", "-v", "error", *e, "-of", "default=nw=1:nk=1", str(p)], capture_output=True, text=True).stdout.split()
    try: return round(float(q("-show_entries", "format=duration")[0]), 1)
    except (IndexError, ValueError): return None

rows = []
for name in sorted(idx):
    it = idx[name]; prox = album / f"{name}.proxy.mp4"; is_video = prox.exists()
    k = kat.get(name)
    rows.append({
        "datei": name, "typ": "Video" if is_video else "Foto",
        "datum": f"{name[6:8]}.{name[4:6]}.{name[:4]}", "uhrzeit": f"{name[9:11]}:{name[11:13]}:{name[13:15]}",
        "original_px": f"{it['w']}x{it['h']}", "dauer_s": probe(prox) if is_video else "",
        "ort": (k[2] if k else tag.get(name[:8], "")),
        "inhalt": (k[4] if k else ""), "beste_stelle_s": (k[5] if k else ""),
        "fremde": (k[6] if k else ""), "akos": (k[7] if k else ""), "eignung": (k[8] if k else ""),
        "im_drehbuch": ", ".join(used.get(name, [])),
    })

out = root / "05_proxies"
with (out / "medienliste.csv").open("w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
vids = [r for r in rows if r["typ"] == "Video"]; fotos = [r for r in rows if r["typ"] == "Foto"]
hdr = ("Quelle: geteiltes Google-Fotos-Album (Originale dort). Dateiname = Aufnahmezeit laut Album (JJJJMMTT_HHMMSS). "
       "Lokal laden: `python3 -I scripts/album_fetch.py <album.html> --download-videos 05_proxies/album` bzw. `--download-photos`. "
       "Erzeugt mit `scripts/medienliste.py`; Inhalt/Eignung aus `szenenkatalog.md`, Verwendung aus `drehbuch.md`.\n\n")
esc = lambda s: str(s).replace("|", "/")
(out / "medienliste_videos.md").write_text(
    f"# Medienliste Videos – {len(vids)} Videos, {sum(r['dauer_s'] or 0 for r in vids)/60:.1f} min gesamt\n" + hdr +
    "| Datei | Datum | Uhrzeit | Dauer s | Original | Ort | Inhalt | Beste Stelle s | Fremde | Akos | Eignung | Im Drehbuch |\n|---|---|---|---|---|---|---|---|---|---|---|---|\n" +
    "\n".join(f"| {r['datei']} | {r['datum']} | {r['uhrzeit']} | {r['dauer_s']} | {r['original_px']} | {esc(r['ort'])} | {esc(r['inhalt'])} | {esc(r['beste_stelle_s'])} | {esc(r['fremde'])} | {esc(r['akos'])} | {esc(r['eignung'])} | {r['im_drehbuch']} |" for r in vids) + "\n",
    encoding="utf-8")
(out / "medienliste_fotos.md").write_text(
    f"# Medienliste Fotos – {len(fotos)} Fotos\n" + hdr +
    "| Datei | Datum | Uhrzeit | Original | Ort (Tag) | Im Drehbuch |\n|---|---|---|---|---|---|\n" +
    "\n".join(f"| {r['datei']} | {r['datum']} | {r['uhrzeit']} | {r['original_px']} | {esc(r['ort'])} | {r['im_drehbuch']} |" for r in fotos) + "\n",
    encoding="utf-8")
print(f"{len(rows)} Einträge: {len(vids)} Videos, {len(fotos)} Fotos; im Drehbuch verwendet: {sum(1 for r in rows if r['im_drehbuch'])}")
