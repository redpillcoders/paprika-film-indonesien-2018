# Changelog paprikarider/indonesien-2018

- 2026-12-11T20:14:20Z · Projektordner angelegt (Modus documentary).

## 2026-12-11 – Wiederaufbau nach Rechnerwechsel, Skill geprüft mit skillevaluator und skill-inspector
- Projekt neu angelegt (lia-video-standard new_project.py), Repo-Struktur ohne Rohmaterial (.gitignore).
- Skripte neu: align_plate, transition, match_lut, make_look_lut, drehbuch2storyboard, check_sources, album_fetch (mit Fehlerbehandlung, Fehlerpfade getestet).
- DJI-D-Log-LUT neu geladen (sha256 7f6aa2…a92b identisch); Look `look_paprika_kino_sonne_v5.cube` aus gespeicherter Kette neu gebacken (mittlere Änderung 0,0557, max 0,200 – identisch).
- Album: Index 290 Einträge, 290 Fotos neu geladen; Videos laden im Hintergrund.
- Skill `zeichnung-real-uebergang` v1.1.0 im Repo unter `skills/`:
  - skillevaluator 1.4.0 `tier1 --no-llm`: erst FAIL (Python-Bytecode im Skill = 9× HIGH Supply Chain; Qualität 79,5 C), nach Korrektur PASSED, Qualität 88,0 B (Correctness 80, Discoverability 95, Reliability 85, Efficiency 100). Publication INCOMPLETE, weil Tier 2/3 nicht liefen (kein Provider-Schlüssel, kein Docker).
  - skill-inspector / SkillSpector 2.13.7: erst 36/100 CAUTION (Mixed-Script durch „Delta“-Zeichen, fehlende Tool-Deklaration), danach 15/100 LOW SAFE; verbleibend 4× MEDIUM subprocess (ffmpeg/ffprobe mit Argumentliste, ohne Shell) – begründet.
  - Berichte in `09_review/skill-pruefung/`.

## 2026-12-12 – Repo angelegt, Konzept wiederhergestellt
- Repo `redpillcoders/paprika-film-indonesien-2018` (privat, von Akos angelegt) angebunden und gepusht.
- Aus dem Gesprächsverlauf wiederhergestellt: konzept.md (Entwurf 2, Zielzeit 30 min, 14 offene Fragen), drehbuch.md (Entwurf 2 chronologisch, 103 Takte, 14:50, 32 % gezeichnet – identisch mit Stand 21.11.), aussagen.md (A-01…A-38), stil_zeichnung.md mit Übergangsregel, szenenkatalog.md; storyboard.md/clipliste.md neu erzeugt.
- scripts/check_beats.py ins Projekt übernommen (Exit 0). README.md als Einstieg für Reviews (Gemini), CLAUDE.md als Projektkarte.
- album_index.json nicht ins Repo (enthält Freigabe-Links zu den Album-Fotos).
