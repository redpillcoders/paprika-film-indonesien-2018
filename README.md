# Paprika Rider – Indonesien 2018 (Dokumentarfilm)

Hybrid-Doku über Akos' Radreise durch Indonesien (Mai–August 2018): gezeichnete und animierte Szenen für das, was keine Kamera gesehen hat, echte Drohnen- und Kameraaufnahmen für alles andere. Ungarischer Voiceover (Akos spricht selbst), Untertitel DE/EN, YouTube-Kanal „Paprika Rider“.

**Ist-Zustand mit allen Speicherorten:** [`IST-ZUSTAND.md`](IST-ZUSTAND.md)

**Stand:** Konzept-Phase, zur Freigabe durch Akos. Drehbuch für die ersten ~15 min steht; Ziel sind 30 min, die zweite Hälfte kommt aus dem August-Material (Mac) und weiteren Erinnerungen.

## Zum Lesen (Reihenfolge)
1. [`06_storyboard/konzept.md`](06_storyboard/konzept.md) – Form, Geschichte (Pass 1), Kapitel mit Zeiten, Regeln, Kosten, offene Fragen.
2. [`06_storyboard/drehbuch.md`](06_storyboard/drehbuch.md) – jede Szene: Länge, Träger (gezeichnet/echt), was zu sehen ist, Bewegung, Ton, Sprechtext (deutsche Prüffassung) mit Beleg, Quelle.
3. [`06_storyboard/storyboard.md`](06_storyboard/storyboard.md) und [`clipliste.md`](06_storyboard/clipliste.md) – aus dem Drehbuch erzeugt (Tabelle mit Zeitcodes; Liste der zu zeichnenden Clips).
4. [`06_storyboard/aussagen.md`](06_storyboard/aussagen.md) – Register aller belegten Aussagen (A-01…A-38); jeder Sprechtext verweist darauf.
5. [`06_storyboard/stil_zeichnung.md`](06_storyboard/stil_zeichnung.md) – Look der Zeichnungen, Figur, Prompt-Regeln, **Übergangsregel Zeichnung ↔ Real**.
6. [`05_proxies/szenenkatalog.md`](05_proxies/szenenkatalog.md) – Sichtung aller Album-Videos und Fotos (was ist wo, beste Stellen, Lücken).
7. [`skills/zeichnung-real-uebergang/`](skills/zeichnung-real-uebergang/SKILL.md) – der erprobte Ablauf für den Übergang Zeichnung → echte Aufnahme (mit Skripten, Look-LUT, Fallen).

## Für eine Review (z. B. mit Gemini) – worauf achten
- Trägt die Geschichte? Frage des Films (A-07), Plants/Payoffs (Bier → Avocado-Saft; „nie geschoben“ → 15 km Schieben am Bromo), Wendung Ketambe.
- Ist jeder Sprechtext belegt (Aussage-ID) und nichts erfunden? Dokumentarmodus: keine gezeigten Ereignisse, die nicht stattfanden.
- Animationsanteil ≤ 40 %, Sprechtempo ≤ 2,2 Wörter/s, bewusste Stillen – geprüft mit `scripts/check_beats.py` (Exit 0).
- Offene Fragen stehen gesammelt in `konzept.md`.

## Was nicht im Repo liegt
Rohmaterial, Proxies, generierte Bilder und Videos, Renders (siehe `.gitignore`). Album-Proxies lassen sich mit `scripts/album_fetch.py` aus dem geteilten Google-Fotos-Album neu laden. Am 11.12.2026 ging der Cloud-Arbeitsordner verloren; alle Textdateien hier sind aus dem Gesprächsverlauf wiederhergestellt, die gezeichneten Takes existieren nur noch in den an Akos geschickten Rohfilmen.

## Prüfskripte
```bash
pip install -r requirements.txt          # opencv-python-headless, numpy; außerdem ffmpeg
python3 -I scripts/drehbuch2storyboard.py .     # Storyboard + Clipliste aus dem Drehbuch
python3 -I scripts/check_beats.py 06_storyboard/storyboard.md
python3 -I scripts/check_sources.py .           # braucht die Proxies lokal
```
