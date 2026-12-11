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

## Offen
- Repo anlegen (Akos, GitHub verweigert Anlage aus der Session) → add_repo, push.
- Drehbuch, Konzept, Aussagen-Register: Akos lädt die per Chat geschickten Fassungen hoch.
- animatic.py, gen_image.py, gen_video.py, check_prompts.py, check_beats.py neu schreiben.
- Generierte Takes (Bilder, Kling-Clips) verloren; nur als gesendete Videos erhalten.
