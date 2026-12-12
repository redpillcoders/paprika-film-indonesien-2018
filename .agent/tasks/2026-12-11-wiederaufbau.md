# Task: Wiederaufbau Projekt nach Rechnerwechsel + Skill-Prüfung
Status: in Arbeit · Start 2026-12-11

## Ziel / Abnahme
- Projekt `indonesien-2018` als Repo `redpillcoders/paprika-film-indonesien-2018` (ohne Rohmaterial), gepusht.
- Skripte, LUTs, Skill `zeichnung-real-uebergang` wieder vorhanden; Skill mit skillevaluator und skill-inspector geprüft.
- Album-Proxies und Fotos neu geladen, `check_sources.py` Exit 0, sobald Drehbuch wieder da ist.

## Entscheidungen
- Große Medien nicht ins Repo (.gitignore); Protokolle (shot.json, costs.jsonl), Drehbuch, Skripte, LUTs ja.
- Skill liegt im Repo unter `skills/`, Installation per Symlink nach `~/.claude/skills/`.
- Look v5 aus gespeicherter Kette neu gebacken; Kennzahlen identisch (0,0557 / 0,200). DJI-LUT neu geladen, sha256 identisch.

## Erledigt (mit Nachweis)
- Gerüst per lia-video-standard `new_project.py`; Skripte align_plate, transition, match_lut, make_look_lut, drehbuch2storyboard, check_sources, album_fetch neu (py_compile ok).

- Skill v1.1.0: skillevaluator Tier 1 PASSED 88,0 B; SkillSpector 15/100 SAFE (Berichte 09_review/skill-pruefung/).
- Album: 290 Fotos neu geladen.

- 2026-12-12: Repo angelegt (Akos), gepusht. Konzept, Drehbuch (103 Takte, 14:50, 32 % – identisch mit Stand 21.11.), Aussagen-Register, Stil/Übergangsregel, Szenenkatalog, README, CLAUDE.md aus dem Gesprächsverlauf wiederhergestellt; check_beats Exit 0; check_sources 1 Befund (Übergangsrender v004 fehlt lokal).

## Offen
- uebergang_schiff_kino_v004.mp4 von Akos hochladen lassen (für check_sources und Rohfilm).
- Interview-Abschriften (Blöcke 1–5) verloren; bei Bedarf neu aufnehmen.
- animatic.py, gen_image.py, gen_video.py, check_prompts.py, check_beats.py neu schreiben.
- Skillevaluator Tier 2/3: braucht Provider-Schlüssel (z. B. NVIDIA_API_KEY) und Docker oder --env-mode local.
- Generierte Takes (Bilder, Kling-Clips) verloren; nur als gesendete Videos erhalten.
