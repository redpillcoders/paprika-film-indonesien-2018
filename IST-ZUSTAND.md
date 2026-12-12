# Ist-Zustand – Paprika Rider „Indonesien 2018“ (Stand 2026-12-12)
Zweck: Ausgangslage für die Prüfung (Gemini) und für die nächsten Arbeitssitzungen. Was ist da, wo liegt es, was fehlt.

## 1. Wo liegt was
| Ort | Inhalt | Link |
|---|---|---|
| GitHub (privat) | Text, Skripte, LUTs, Prüfberichte, Skill, **komplette Medienlisten** – keine Fotos/Videos | https://github.com/redpillcoders/paprika-film-indonesien-2018 |
| **Google Fotos, geteiltes Album** | **Quelle aller Album-Medien:** 290 Einträge = 86 Videos (64,5 min) + 204 Fotos, 28.05.–28.07.2018 | https://photos.app.goo.gl/Xsrffx3ti18NgM4j7 |
| Akos' Mac | August-Material (Dieng, Bromo, Karneval, letztes Foto), Originale DSC/DJI in voller Qualität | – (bei Bedarf liefert Akos) |
| Google Drive `04_LUTs_Grade` | DJI-D-Log-LUT (+ Improv), Sonne-Look v5 | https://drive.google.com/drive/folders/1rzTaMssIXdZSKIqi_Eir6QmtV1O2BWy4 |
| Google Drive, Sicherung | Git-Bundle des Repos vom 12.12. | `paprika-film-indonesien-2018_2026-12-12.bundle` |
| Bei Akos (Chat) | gesendete Renders: `uebergang_schiff_kino_v004.mp4` (Referenz-Übergang), Rohfilm v003 | – |

**Medienlisten (vollständig):** [`05_proxies/medienliste_videos.md`](05_proxies/medienliste_videos.md) (86 Videos: Datum, Uhrzeit, Dauer, Originalauflösung, Ort, Inhalt, beste Stelle, Fremde/Akos im Bild, Eignung, Verwendung im Drehbuch), [`05_proxies/medienliste_fotos.md`](05_proxies/medienliste_fotos.md) (204 Fotos), [`05_proxies/medienliste.csv`](05_proxies/medienliste.csv) (alle 290 als Tabelle). 47 Einträge sind im Drehbuch bereits verwendet. Neu erzeugen: `python3 -I scripts/medienliste.py`.

**Medien in eine Session holen** (die Session lädt selbst aus dem Album, nichts muss kopiert werden):
```bash
curl -sL -o <scratch>/album.html "https://photos.app.goo.gl/Xsrffx3ti18NgM4j7"
python3 -I scripts/album_fetch.py <scratch>/album.html --index 05_proxies/album_index.json
python3 -I scripts/album_fetch.py <scratch>/album.html --download-videos 05_proxies/album        # Vorschau 720p zum Sichten (ca. 945 MB)
python3 -I scripts/album_fetch.py <scratch>/album.html --download-photos 00_brief/referenzen/google_photos
python3 -I scripts/album_fetch.py <scratch>/album.html --download-videos 01_source_video --original --only-file 20180531_131049   # Original für Übergang/Schnitt
python3 -I scripts/album_fetch.py <scratch>/album.html --download-photos 02_source_images --original --only-file 20180531_111216
```
Qualität im Album (gemessen): Drohne bis 3840×2160, Nikon-Video 1920×1080 bei ca. 20 Mbit/s, Nikon-Foto 4928×3264 (Datei ca. 0,8 MB, also von Google komprimiert). Für die Endfassung die Originale vom Mac bevorzugen.

## 2. Konzept und Drehbuch (im Repo)
| Datei | Stand |
|---|---|
| `06_storyboard/konzept.md` | Entwurf 2: Hybrid, chronologisch ab Kuala Lumpur, Zielzeit 30 min, Animation ≤ 40 %, Kosten, 14 offene Fragen |
| `06_storyboard/drehbuch.md` | Entwurf 2 + Prolog (andere Session, 12.12.): 106 Szenen, 15:12 min, 34 % gezeichnet; Kapitel 1–7 |
| `06_storyboard/storyboard.md`, `clipliste.md` | daraus erzeugt; 40 gezeichnete Clips, davon 31 neu |
| `06_storyboard/aussagen.md` | 41 belegte Aussagen (A-01…A-41) |
| `06_storyboard/stil_zeichnung.md` | **Master-Stil Ligne claire (ab 12.12.)**, Figur, Prompt-Regeln, Übergangsregel |
| `05_proxies/szenenkatalog.md` | Sichtung aller Album-Videos und -Fotos |
Prüfungen: `check_beats.py` Exit 0; `check_sources.py` 1 Befund (Referenz-Übergang fehlt lokal).

## 3. Werkzeuge (im Repo)
- Skripte: `align_plate.py` (Deckungsprüfung Zeichnung/Real), `transition.py` (Malflecken-Übergang mit Grade), `match_lut.py` (Shot-Match), `make_look_lut.py` (Look als .cube), `drehbuch2storyboard.py`, `check_beats.py`, `check_sources.py`, `album_fetch.py` (Album laden/reparieren).
- Skill `skills/zeichnung-real-uebergang` v1.1.0: skillevaluator Tier 1 bestanden (Qualität 88/100, B), SkillSpector 15/100 SAFE. Tier 2/3 nicht gelaufen (kein API-Schlüssel, kein Docker).
- Look: `07_grade/luts/look_paprika_kino_sonne_v5.cube` (+ Kette), DJI-Konvertierung (sha256 der Original-ZIP geprüft).
- Noch nicht neu geschrieben: Bild-/Videogenerierung (`gen_image.py`, `gen_video.py`), Prompt-Prüfung (`check_prompts.py`), Rohfilm (`animatic.py`).

## 4. Verloren beim Rechnerwechsel (11.12.) – nicht wiederherstellbar
- Alle generierten Takes (gezeichnete Bilder Kuala Lumpur, Ketambe, Schiff, Figurenblatt; Kling-Clips) – nur noch als Teil der an Akos geschickten Rohfilme/Übergangsvideos vorhanden.
- Interview-Abschriften Blöcke 1–5 als Dateien (Aussagen stehen im Register).
- Kostenbuch-Datei; laut letztem Stand 8,56 USD ausgegeben (Deckel 10 USD).

## 5. Nächste Schritte
1. Akos: `uebergang_schiff_kino_v004.mp4` bereitstellen; August-Material vom Mac bei Bedarf.
2. Gemini: Review von Konzept und Drehbuch gegen diesen Ist-Zustand.
3. Neue Sessions mit Aufgaben aus der Review; Medien per `album_fetch.py` direkt aus Google Fotos.
