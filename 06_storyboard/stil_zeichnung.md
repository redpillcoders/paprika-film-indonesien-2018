# Stil der Zeichnungen und Übergänge – Indonesien 2018
Stand 2026-11-21, wiederhergestellt 2026-12-12 aus dem Gesprächsverlauf (Entscheidungen von Akos).

## Look der gezeichneten Szenen (entschieden 20.11.)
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
