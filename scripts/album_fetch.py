#!/usr/bin/env python3
"""Google-Fotos-Album (geteilter Link) indizieren, Fotos/Videos laden und abgeschnittene Video-Proxies neu laden.
Aufruf:
  python3 -I scripts/album_fetch.py <album.html> --index 05_proxies/album_index.json
  python3 -I scripts/album_fetch.py <album.html> --download-photos 00_brief/referenzen/google_photos [--width 900]
  python3 -I scripts/album_fetch.py <album.html> --download-videos 05_proxies/album
  python3 -I scripts/album_fetch.py <album.html> --repair 05_proxies/album [--only 20180605_125706]
album.html: vorher mit `curl -sL -o <scratch>/album.html <Album-Link>` holen (untrauter Inhalt, wird nur geparst).
Dateiname = Aufnahmezeit UTC aus dem Album (JJJJMMTT_HHMMSS).
Video-Erkennung: `=m22` liefert ein 720p-Video (Weiterleitung), bei Fotos einen Fehler. Mit --original: Fotos `=d` (volle Auflösung, z. B. Nikon 4928×3264), Videos `=dv` (Originaldatei, Drohne bis 3840×2160) – für Übergänge und Schnitt; Ziel dann z. B. 01_source_video/ bzw. 02_source_images/.
Prüfung „abgeschnitten“: gezählte Bilder / Bildrate < 95 % der Container-Dauer (Verbindungsabbruch beim Download).
Ersetzt einen Proxy nur, wenn die neue Datei vollständig ist; die alte bleibt als .abgeschnitten.mp4 liegen."""
import argparse, json, re, subprocess, shutil
from datetime import datetime, timezone
from pathlib import Path

a = argparse.ArgumentParser(); a.add_argument("html"); a.add_argument("--index"); a.add_argument("--repair"); a.add_argument("--only", action="append")
a.add_argument("--download-photos"); a.add_argument("--download-videos"); a.add_argument("--width", type=int, default=900)
a.add_argument("--original", action="store_true", help="Originale statt Vorschau: Fotos in voller Auflösung (=d), Videos im Originalformat (=dv)")
a.add_argument("--only-file", action="append", help="nur diese Einträge (JJJJMMTT_HHMMSS), mehrfach möglich")
o = a.parse_args()
h = Path(o.html).read_text(encoding="utf-8", errors="replace")
items = {}
for m in re.finditer(r'\["(AF1Qip[\w-]+)",\["(https://lh3\.googleusercontent\.com/pw/[\w-]+)",(\d+),(\d+)', h):
    t = re.search(r'\]\],(\d{13}),', h[m.end():m.end() + 600])   # Aufnahmezeit folgt nach dem Bildblock
    if not t: continue
    name = datetime.fromtimestamp(int(t.group(1)) / 1000, tz=timezone.utc).strftime("%Y%m%d_%H%M%S")
    items[name] = {"id": m.group(1), "url": m.group(2), "w": int(m.group(3)), "h": int(m.group(4))}
print(f"{len(items)} Einträge im Album")
if o.index:
    Path(o.index).write_text(json.dumps(items, indent=1, sort_keys=True), encoding="utf-8"); print(f"Index: {o.index}")

def probe(p):
    q = lambda *e: subprocess.run(["ffprobe", "-v", "error", *e, "-of", "default=nw=1:nk=1", str(p)], capture_output=True, text=True).stdout.split()
    try:
        dur = float(q("-show_entries", "format=duration")[0]); num, den = q("-select_streams", "v:0", "-show_entries", "stream=r_frame_rate")[0].split("/")
        n = int(q("-select_streams", "v:0", "-count_packets", "-show_entries", "stream=nb_read_packets")[0])
        return dur, n / (float(num) / float(den))
    except (IndexError, ValueError): return 0.0, 0.0

def curl(url, out):
    return subprocess.run(["curl", "-sL", "--retry", "5", "--retry-all-errors", "-C", "-", "-o", str(out), url]).returncode

if o.download_photos:
    d = Path(o.download_photos); d.mkdir(parents=True, exist_ok=True)
    for name, it in sorted(items.items()):
        if o.only_file and name not in o.only_file: continue
        f = d / f"{name}.jpg"
        if not f.exists(): curl(f"{it['url']}={'d' if o.original else 'w' + str(o.width)}", f)
    print(f"Fotos: {len(list(d.glob('*.jpg')))} in {d}")

def fetch_video(name, it, d, ref_dur=0.0):
    tmp = d / f"{name}.neu.mp4"
    for _ in range(4):
        curl(it["url"] + ("=dv" if o.original else "=m22"), tmp); nd, nr = probe(tmp)
        if nd and nr >= 0.95 * nd and nd >= 0.95 * ref_dur: return tmp, nd, nr
    nd, nr = probe(tmp); return tmp, nd, nr

if o.download_videos:
    d = Path(o.download_videos); d.mkdir(parents=True, exist_ok=True); ok = bad = 0
    for name, it in sorted(items.items()):
        target = d / (f"{name}.mp4" if o.original else f"{name}.proxy.mp4")   # Originale nicht als Proxy benennen
        if target.exists() or (o.only_file and name not in o.only_file): continue
        tmp, nd, nr = fetch_video(name, it, d)
        if nd and nr >= 0.95 * nd: shutil.move(tmp, target); ok += 1
        else: tmp.unlink(missing_ok=True); bad += (nd > 0)   # nd == 0: Foto, kein Video
    print(f"Videos geladen: {ok}, unvollständig: {bad}")

if o.repair:
    d = Path(o.repair); bad = []
    for p in sorted(d.glob("*.proxy.mp4")):
        stem = p.name.split(".")[0]
        if o.only and stem not in o.only: continue
        dur, real = probe(p)
        if dur == 0 or real < 0.95 * dur: bad.append((stem, dur, real))
    print(f"abgeschnitten: {len(bad)}")
    for stem, dur, real in bad:
        it = items.get(stem)
        if not it: print(f"  {stem}: nicht im Album gefunden"); continue
        tmp, nd, nr = fetch_video(stem, it, d, dur)
        if nd and nr >= 0.95 * nd and nd >= 0.95 * dur:
            p = d / f"{stem}.proxy.mp4"; shutil.move(p, d / f"{stem}.abgeschnitten.mp4"); shutil.move(tmp, p)
            print(f"  {stem}: ersetzt, {real:.1f}s → {nr:.1f}s")
        else:
            print(f"  {stem}: weiterhin unvollständig ({nr:.1f}/{nd:.1f}s), alte Datei bleibt")
