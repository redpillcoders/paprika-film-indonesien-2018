# Ist-Zustand – Paprika Rider „Indonesien 2018“ (Stand 2026-12-12)
Zweck: Ausgangslage für die Prüfung (Gemini) und für die nächsten Arbeitssitzungen. Was ist da, wo liegt es, was fehlt.

## 1. Wo liegt was
| Ort | Inhalt | Link |
|---|---|---|
| GitHub (privat) | Text, Skripte, LUTs, Prüfberichte, Skill – **keine** Fotos/Videos | https://github.com/redpillcoders/paprika-film-indonesien-2018 |
| Google Drive, Projektordner | Medien für die Arbeit | https://drive.google.com/drive/folders/1k1qIqPG9Pvc977p_2V4FPH4ykKOg1ugW |
| ↳ `01_Album_Google_Fotos_Originale` | alle 290 Album-Einträge (204 Fotos, 86 Videos) in Originalqualität – **von Akos hochzuladen** | https://drive.google.com/drive/folders/1KsL67vbd3kKlcogX089hM6UdiLo3TcDX |
| ↳ `02_Mac_Originale_DSC_DJI_August` | Originale vom Mac: Nikon DSC, DJI-Drohne, August (Dieng, Bromo, Karneval, letztes Foto) – **von Akos hochzuladen** | https://drive.google.com/drive/folders/1l6A49U4_yAxxqlGJmZ3pDVsunVVnmSDQ |
| ↳ `03_Renders_Uebergang_Rohfilme` | gesendete Renders: `uebergang_schiff_kino_v004.mp4` (Referenz-Übergang), Rohfilm v003 – **von Akos hochzuladen** | https://drive.google.com/drive/folders/1FujNuBovV0xGnjN_I0TIuMMiue6kD6zI |
| ↳ `04_LUTs_Grade` | DJI-D-Log-LUT (+ Improv), Sonne-Look v5 – hochgeladen, Größen geprüft | https://drive.google.com/drive/folders/1rzTaMssIXdZSKIqi_Eir6QmtV1O2BWy4 |
| Google Drive, Sicherung | Git-Bundle des Repos vom 12.12. | `paprika-film-indonesien-2018_2026-12-12.bundle` |
| Google Fotos | geteiltes Album „Indonesien“ (Quelle der Album-Medien) | Link bei Akos |

Warum Akos die Medien selbst hochlädt: Der Drive-Zugang der Cloud-Session nimmt nur Dateien bis ca. 7 MB an; die Videos sind bis 45 MB groß, die Originale größer. Aus dem Album geladene Kopien in der Session sind Vorschauen (Fotos 900 px breit, Videos 720p) und taugen nur zum Sichten.

## 2. Konzept und Drehbuch (im Repo)
| Datei | Stand |
|---|---|
| `06_storyboard/konzept.md` | Entwurf 2: Hybrid, chronologisch ab Kuala Lumpur, Zielzeit 30 min, Animation ≤ 40 %, Kosten, 14 offene Fragen |
| `06_storyboard/drehbuch.md` | Entwurf 2: 103 Szenen, 14:50 min, 32 % gezeichnet; Kapitel 1–7 |
| `06_storyboard/storyboard.md`, `clipliste.md` | daraus erzeugt; 37 gezeichnete Clips, davon 27 neu |
| `06_storyboard/aussagen.md` | 38 belegte Aussagen (A-01…A-38) |
| `06_storyboard/stil_zeichnung.md` | Zeichenstil, Figur, Prompt-Regeln, Übergangsregel |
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
1. Akos: Medien in die Drive-Ordner 01–03 laden (Anleitung im Chat vom 12.12.).
2. Gemini: Review von Konzept und Drehbuch gegen diesen Ist-Zustand.
3. Neue Sessions mit Aufgaben aus der Review; Medien aus Drive bzw. per `album_fetch.py`.
