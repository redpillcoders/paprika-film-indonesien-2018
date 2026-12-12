# CLAUDE.md – paprika-film-indonesien-2018

Videoprojekt nach `redpillcoders/lia-video-standard` (Modus documentary). Vor jeder Arbeit lesen: `README.md` (Karte), `06_storyboard/konzept.md` (Stand, offene Fragen), letzter Task-Record in `.agent/tasks/`.

## Regeln dieses Projekts
- **Nach jedem Arbeitsschritt committen und pushen.** Der Cloud-Arbeitsordner ging am 11.12.2026 einmal komplett verloren.
- Medienquelle ist das Google-Fotos-Album (Link und Ladebefehle in `IST-ZUSTAND.md`); Übersicht aller Medien: `05_proxies/medienliste_*.md`.
- Rohmaterial, Proxies, generierte Takes und Renders nie ins Repo (`.gitignore`); nur Text, Skripte, LUTs, Protokolle (`shot.json`, `costs.jsonl`), Prüfberichte.
- Drehbuch ist die einzige Quelle: Änderungen nur in `06_storyboard/drehbuch.md`, danach `scripts/drehbuch2storyboard.py`, `scripts/check_beats.py`, `scripts/check_sources.py`.
- Dokumentarmodus: Sprechtext nur mit Aussage-ID aus `aussagen.md`; nichts zeigen, was nicht passiert ist; gezeichnete Szenen als „Rekonstrukció“ kennzeichnen (AIV-001).
- Übergänge Zeichnung ↔ Real nur nach Skill `skills/zeichnung-real-uebergang` (Akos: „für immer behalten“).
- Bezahlte Generierung nur mit Budgetfreigabe von Akos je Kapitel; vor jedem Aufruf Kostendeckel prüfen (AIV-002). API-Schlüssel nie in Dateien.
- Dritte nicht als Bildreferenz an Generatoren (AIV-003); keine Marken-/Personen-/Studionamen in Prompts (AIV-004).
- Nichts veröffentlichen.
- Sprache: Deutsch; Endfassung Voiceover Ungarisch; kein Gendern (generisches Maskulinum).
