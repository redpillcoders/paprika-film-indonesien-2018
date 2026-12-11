#!/usr/bin/env python3
"""Übergang Zeichnung → Real (Signatur des Films): gezeichneter Clip endet auf einer deckungsgleichen Platte,
die Platte wird gehalten und per Malflecken-Maske ins echte Bild aufgelöst, das echte Bild läuft weiter.
Aufruf:
  python3 -I scripts/transition.py <gezeichnet.mp4> <echt.mp4> <out.mp4> --real-in 0.5 --real-out 25
      [--hold 1.5] [--dur 1.5] [--soft 0.15] [--style paint|dissolve] [--freeze]
      [--lut konvertierung.cube --lut-mix 0.65] [--primary "<filter>"] [--look look.cube] [--drawn-lut shotmatch.cube]
      [--sat 1.1] [--size 1280x720] [--finish] [--vignette PI/8]
--freeze    echtes Bild steht während der Überblendung (erstes Bild geklont) und läuft danach ab --real-in weiter;
            nötig, wenn die Kamera vor Ende der Überblendung losfährt.
--primary   Primärkorrektur nur fürs echte Bild, nach der Konvertierung, vor dem Look (z. B. Schatten anheben).
--look      Look-LUT nach der Konvertierung (z. B. 07_grade/luts/look_paprika_kino_sonne_v5.cube), nur echtes Bild.
--drawn-lut Shot-Match-LUT für den gezeichneten Clip (scripts/match_lut.py), damit die Farben am Übergang nicht springen.
--finish    Filmfinish über alles: Lichthof (Halation), weiche Vignette, Korn.
Standard Paprika Rider (Pilot Kraftwerksschiff, v004): --hold 4 --dur 3 --soft 0.3 --style paint --freeze --lut-mix 1
  --look look_paprika_kino_sonne_v5.cube --size 1920x1080 --finish --vignette "PI/9".
Voraussetzung: letztes Bild des gezeichneten Clips deckt sich mit dem echten Bild bei --real-in (scripts/align_plate.py)."""
import argparse, subprocess, sys

a = argparse.ArgumentParser()
a.add_argument("drawn"); a.add_argument("real"); a.add_argument("out")
a.add_argument("--real-in", type=float, required=True); a.add_argument("--real-out", type=float, required=True)
a.add_argument("--hold", type=float, default=1.5); a.add_argument("--dur", type=float, default=1.5); a.add_argument("--soft", type=float, default=0.15)
a.add_argument("--style", choices=["paint", "dissolve"], default="paint"); a.add_argument("--freeze", action="store_true")
a.add_argument("--lut"); a.add_argument("--lut-mix", type=float, default=0.65); a.add_argument("--look"); a.add_argument("--drawn-lut")
a.add_argument("--primary", default="", help="Primärkorrektur nur echtes Bild, nach Konvertierung, vor Look, z. B. eq=gamma=1.1")
a.add_argument("--sat", type=float, default=1.1); a.add_argument("--size", default="1280x720"); a.add_argument("--finish", action="store_true")
a.add_argument("--vignette", default="PI/8"); a.add_argument("--fps", type=int, default=25)
o = a.parse_args()
if o.dur > o.hold: sys.exit("--dur muss ≤ --hold sein: die Überblendung soll im ruhenden Endbild liegen")
W, H = o.size.split("x")
from pathlib import Path
for p in [o.drawn, o.real] + [x for x in (o.lut, o.look, o.drawn_lut) if x]:
    if not Path(p).is_file(): sys.exit(f"Datei fehlt: {p}")
if o.real_out <= o.real_in: sys.exit("--real-out muss größer als --real-in sein")

def dur(p):
    q = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True)
    try: return float(q.stdout)
    except ValueError: sys.exit(f"Video nicht lesbar: {p} ({q.stderr.strip()[-200:]})")

d_drawn = dur(o.drawn)
norm = f"scale={W}:{H}:flags=lanczos,setsar=1,fps={o.fps},format=gbrp"
conv = ""
if o.lut:
    conv = (f"split[ga][gb];[gb]lut3d={o.lut}[gc];[ga][gc]blend=all_mode=normal:all_opacity={o.lut_mix}," if o.lut_mix < 1 else f"lut3d={o.lut},")
grade = conv + (f"{o.primary}," if o.primary else "") + (f"lut3d={o.look}," if o.look else f"eq=saturation={o.sat},")
dgrade = f"lut3d={o.drawn_lut}," if o.drawn_lut else ""
x, y = "(X/W*1280)", "(Y/H*720)"
noise = (f"((sin({x}*0.031+{y}*0.017)+sin({x}*0.013-{y}*0.029+1.7)+0.5*sin({x}*0.071+{y}*0.053+0.3)"
         f"+sin(({x}-{y})*0.011+2.1)+0.5*sin({y}*0.047-{x}*0.007+4.0))/4+1)/2")
m = f"(0.55*{noise}+0.45*(1-Y/H))"; s = o.soft
alpha = f"clip(((1-P)*(1+2*{s})-{s}-{m})/{s},0,1)"
off = d_drawn + o.hold - o.dur
xf = (f"xfade=transition=custom:duration={o.dur}:offset={off:.3f}:expr='A*(1-{alpha})+B*{alpha}'"
      if o.style == "paint" else f"xfade=transition=fade:duration={o.dur}:offset={off:.3f}")
freeze = f",tpad=start_mode=clone:start_duration={o.dur}" if o.freeze else ""
finish = ""
if o.finish:   # Lichthof: nur Spitzlichter, weich, warm getönt, screen 15 %; dann Vignette und Korn
    finish = (",split[fa][fb];[fb]curves=all='0/0 0.72/0 1/1',gblur=sigma=14,colorchannelmixer=rr=1:gg=0.5:bb=0.3[fh];"
              f"[fa][fh]blend=all_mode=screen:all_opacity=0.15,format=yuv420p,vignette=angle={o.vignette}:mode=forward,noise=alls=5:allf=t+u")
fc = (f"[0:v]{dgrade}{norm},tpad=stop_mode=clone:stop_duration={o.hold}[d];"
      f"[1:v]trim={o.real_in}:{o.real_out},setpts=PTS-STARTPTS,{grade}{norm}{freeze}[r];"
      f"[d][r]{xf}{finish},format=yuv420p[v]")
cmd = ["ffmpeg", "-v", "error", "-y", "-i", o.drawn, "-i", o.real, "-filter_complex", fc, "-map", "[v]", "-an",
       "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-tune", "film", "-movflags", "+faststart", o.out]
r = subprocess.run(cmd, capture_output=True, text=True)
if r.returncode: sys.exit(f"ffmpeg-Fehler: {r.stderr.strip()[-600:]}")
print(f"{o.out}: gezeichnet {d_drawn:.2f}s + Halt {o.hold}s, Übergang {o.style} {o.dur}s ab {off:.2f}s"
      f"{' (Realbild eingefroren)' if o.freeze else ''}, echt {o.real_in}–{o.real_out}s, Gesamt {off + o.dur + (o.real_out - o.real_in):.2f}s")
