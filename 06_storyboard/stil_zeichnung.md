# Stil der Zeichnungen und Übergänge – Indonesien 2018
Stand 2026-12-12: Master-Stil European Graphic Novel / Ligne claire festgelegt (Akos). Ältere Teile wiederhergestellt aus dem Gesprächsverlauf (Stand 2026-11-21).

## MASTER-STIL (verbindlich ab 2026-12-12, entschieden von Akos) – gilt für alle kommenden Szenen und Übergänge
Realistischer europäischer Graphic-Novel-Look in Ligne-Claire-Tradition, Vorbild: Atlas-Cloud-Beispielvideo von Akos (Datei/Link im Repo noch nicht hinterlegt – nachtragen, Ablage `09_review/renders/`, nicht versioniert).
- **Linie:** klare, gleichmäßige dunkle Outlines um alle Formen; keine Schraffur-Orgien, keine fotografische Textur, kein Rauschen. Muss eindeutig als Zeichnung lesbar sein (AIV-001).
- **Proportionen:** realistisch – Architektur mit korrekter Perspektive und echten Maßen, Figuren mit natürlichen Körperproportionen (kein Cartoon, kein Manga, keine übergroßen Köpfe).
- **Licht:** atmosphärisch und motiviert (Laternen, Neon, Abendlicht, Tropendunst); weiche Lichtkanten in flächigen Farbfeldern, Schatten in ein bis zwei Stufen.
- **Farbe:** natürliche Farben je Ort, gedeckt, kein Rosa-Stich, „kein LSD-Trip“; Ortsanker bleiben (KL-Hostel blau-violett, Chinatown rot/warm, Dschungel natürliches Grün).
- **Bewegung:** jede gezeichnete Einstellung hat subtile Kamera- oder Parallax-Bewegung (langsame Fahrt, Ebenen gegeneinander) – kein statisches Standbild. Das gilt auch **vor dem Übergang**: die Bewegung läuft bis in den Morph hinein und endet exakt auf der deckungsgleichen Platte (letztes Bild = Platte), sonst entstehen Doppelkonturen.
- **Prompt-Anker (englisch, an jeden Bildprompt):** „realistic European graphic novel style, ligne claire: clean uniform dark ink outlines, realistic architecture and human proportions, flat natural colour fields with soft atmospheric light, one or two shadow tones, no photographic texture, no text, no letters, no logos.“ Keine Künstler-, Serien-, Verlags- oder Studionamen (AIV-004).
- **Übergänge:** Deckung, Farbangleichung und Grade bleiben wie in der Übergangsregel unten. Neu ist die Bewegung vor dem Morph (Punkt 5 „ruhige Kamera“ gilt nur noch für die echte Aufnahme nach der Blende). Ob die Blende selbst Malflecken (Standard v004) oder ein generierter Morph (erstes/letztes Bild) ist, entscheidet der Pilot an 2.3.

## Look der gezeichneten Szenen bis 2026-12-11 (abgelöst durch den Master-Stil oben, nur zur Nachvollziehbarkeit)
- Filmisch gezeichnet, halbrealistisch, handgemalt, leichter Retro-Ton. Inspiration: Comic-Cover-Ästhetik der 80er; **keine** Namen, Logos, Schriften oder Cover-Raster bekannter Spiele oder Studios (Markenrecht; nur der Stil ist frei).
- Dschungel sieht nach Dschungel aus: natürliche Farben, „kein LSD-Trip“ (Akos). Leichter Retro-Hauch erlaubt.
- Kuala Lumpur: weißes Kapselhostel im Raumschiff-Stil mit blau-violettem Licht (nach Akos' Screenshots, nur als Text beschrieben, nicht hochgeladen).
- Je Ort ein eigener Stil-Anker im Prompt, sonst wandert z. B. „Regenwald“ ins Hostel.
- Rosa-Stich vermeiden: Akos wollte „30 % weniger Rosa, 30 % mehr Kino“. Lösung war Neuzeichnen mit ortsbezogenem Anker, nicht Nachfärben.

## Figur Akos
- Aus seinem Figurenblatt (nach drei Fotos, nur Akos zu sehen; Einwilligung in `rights/consent/`).
- Kleidung passend zur Szene: Hitze = Kurzarm-Radtrikot und Shorts; kein Hoodie in den Tropen.
- Rad: Salsa Fargo – im Prompt nur beschrieben: „a dark steel drop-bar gravel touring bicycle with slim tubes, curved road handlebars, yellow rear panniers, a black handlebar bag and a front rack; not a mountain bike“.

## Prompt-Regeln
- Keine Personen-, Marken-, Studio- oder Kameranamen (AIV-004); Prüfung `check_prompts.py` (neu zu schreiben).
- Eine Handlung je Clip (AIV-011), Standbild zuerst (AIV-010), Pilot zuerst (AIV-012), kein generierter Ton (AIV-014).
- Dritte ohne Ähnlichkeit, Ärztin nur Hände oder von hinten (AIV-003).

## Übergangsregel Zeichnung ↔ Real (festgelegt von Akos, 2026-11-21: „Das können wir behalten für immer“)
Referenz: `09_review/renders/uebergang_schiff_kino_v004.mp4` (Akos hat die Datei; im Repo nicht enthalten).
1. **Deckungsgleich:** Die gezeichnete Platte ist eine Nachzeichnung genau des echten Bildes am Übergangspunkt (google/gemini-3.1-flash-image, nur das Realbild als Referenz, Stil nur im Text). Prüfung `scripts/align_plate.py` ≥ 0,60 gesamt / ≥ 0,45 schwächste Zelle.
2. **Malflecken-Übergang, langsam:** 3 s, Kante weich (soft 0,3), von unten nach oben (`scripts/transition.py --style paint --dur 3 --soft 0.3`).
3. **Farbe angeglichen:** Shot-Match der Zeichnung auf das gegradete Realbild (`scripts/match_lut.py`, Stärke 0,8; Ziel Delta E der Mittelfarbe ≤ 5).
4. **Grade:** DJI-Konvertierung → Primär je Shot → Look `07_grade/luts/look_paprika_kino_sonne_v5.cube` → Halation, Vignette PI/9, Korn (`--finish`).
5. **Ruhige Kamera:** Übergang auf stehendem Realbild (`--freeze`), danach läuft die echte Bewegung.
6. **Bewegte Übergänge (geplant, noch nicht erprobt):** Zeichnung → Real: die letzten 2–3 s vor dem Realclip werden vorgezeichnet; Real → Zeichnung: die ersten 2–3 s danach nachgezeichnet. Zwei deckungsgleiche Schlüsselbilder, Übertragung auf jedes Bild per optischem Fluss aus dem echten Clip; Überblendung läuft in der Bewegung. Kosten je Übergang ca. 0,15–0,30 USD. Erst Pilot, dann Standard.
Ausführlich mit Fallen und Messwerten: Skill `skills/zeichnung-real-uebergang/`.

## Videomodell (verbindlich ab 2026-12-13, entschieden von Akos) – Atlas Cloud, Alibaba HappyWan
Im Katalog geprüft am 13.12.2026 (Preview-Modell; Parameter vor jedem Aufruf neu prüfen).
- **Erzähl-Animationen (bis 15–30 s am Stück):** `alibaba/happywan/reference-to-video` mit festem Figuren- und Stilbild in `reference_images`, oder `alibaba/happywan/image-to-video`, wenn ein Keyframe das erste Bild ist. Technisch bis 45 s.
- **Übergänge Zeichnung ↔ Real (2–3 s):** `alibaba/happywan/image-to-video` mit `image` = gezeichnete Platte und `last_image` = echtes Bild 1 des Clips (so heißen die Parameter; `first_frame`/`last_frame` gibt es nicht). Mindestlänge 2 s. Abnahme weiter nach Skill `zeichnung-real-uebergang` (Deckung, Farbe, kein Sprung am Schnitt).
- **Ausweichmodelle:** nur wenn bei komplexen Drohnenfahrten die Geometrie driftet – Seedance (`bytedance/seedance-2.5/image-to-video`) oder Kling (`kwaivgi/kling-v3.0-pro/image-to-video` mit `end_image`).
- **Auflösung:** `720p` für Arbeitsfassungen, `1080p` für Endtakes. **Immer ausdrücklich setzen** – Voreinstellung ist 1080p.
- **Dauer immer ausdrücklich setzen** (`duration`): Voreinstellung ist „smart“ (−1) und wird im Katalog mit 8,10 USD veranschlagt.
- **Ton:** `generate_audio: false` (eigenes Voiceover und Sounddesign); `true` nur für Atmo-Versuche. Preis ist gleich.
- **Kosten (Angebot 13.12.):** 720p = 0,09 USD je Sekunde (8 s = 0,72 USD). 1080p laut Katalog etwa das Doppelte, also rund 2,70 USD für 15 s und 5,40 USD für 30 s – vor jedem Endtake Angebot holen und gegen die Kapitelfreigabe prüfen (AIV-002).
