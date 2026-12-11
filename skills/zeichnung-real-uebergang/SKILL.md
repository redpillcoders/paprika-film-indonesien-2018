---
name: zeichnung-real-uebergang
description: Nahtloser Übergang zwischen gezeichneter/animierter Szene und echter Aufnahme (Animation → Realclip und zurück) für Hybrid-Dokus wie Paprika Rider – deckungsgleiche Nachzeichnung des Realbilds, Deckungsprüfung, Farbangleichung (Shot-Match), langsamer Malflecken-Übergang, Kino-Grade (D-Log → Rec.709 → Look-LUT) mit ffmpeg und als .cube für DaVinci Resolve. Use whenever a drawn, illustrated, AI-generated or Kling/animated shot should flow into real footage or real footage should turn into a drawing, when a match cut "jumps" or "ghosts" during a dissolve, when someone asks for an "Übergang Animation → Real", "Zeichnung wird echt", "match cut drawing to drone shot", or wants a cinematic look/LUT for such a transition – even if they only say "mach den Übergang wie beim Schiff".
---

# Übergang Zeichnung ↔ Real

Ziel: Der Zuschauer sieht dieselbe Stelle erst gezeichnet, dann löst sich die Zeichnung in Malflecken auf und darunter liegt die echte Aufnahme – ohne Ruck in Geometrie, Farbe oder Helligkeit. Referenz: Kraftwerksschiff Banda Aceh (Paprika Rider, Indonesien 2018), von Akos als Standard für alle Übergänge festgelegt.

Warum das schwierig ist: Eine Überblendung verzeiht nichts. Liegt die Zeichnung nur ein paar Pixel daneben, sieht man Doppelkonturen; ist sie heller, kälter oder satter als das gegradete Realbild, springt das Bild; bewegt sich die echte Kamera während der Blende, die Zeichnung aber nicht, reißt die Illusion. Jeder Schritt unten beseitigt eine dieser drei Fehlerquellen und hat eine Messung, damit nicht nach Gefühl abgenommen wird.

## Ablauf (Standbild-Übergang, erprobt)

Skripte liegen in `scripts/` dieses Skills; alle mit `python3 -I` aufrufen (braucht `opencv-python-headless`, `numpy`, ffmpeg).

1. **Übergangspunkt wählen.** Im Realclip eine Stelle suchen, an der die Kamera mindestens so lange ruhig steht, wie die Blende dauert (3 s), oder die man einfrieren kann. Bewegung messen statt schätzen:
   `ffmpeg -i clip.mp4 -t 10 -vf "scale=320:-1,tblend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-" -f null -` – Werte unter ~1 = Stillstand.
2. **Realbild am Übergangspunkt grade-nah ziehen** (D-Log → Rec.709 mit der Hersteller-LUT; DJI Mavic Pro 1: offizielle Phantom-4-D-Log-LUT, gleiche Kurve, siehe `references/davinci.md`). Dieses Bild ist die Vorlage für die Zeichnung.
3. **Deckungsgleiche Nachzeichnung erzeugen.** Nur das Realbild als Referenz, Stil ausschließlich im Text beschreiben, ausdrücklich „exact tracing, keep every object at exactly the same position“ und die markanten Objekte aufzählen. Modell: `google/gemini-3.1-flash-image` (älteres 2.5-flash bleibt fotografisch). Prompt-Vorlage und Fallen: `references/fallen.md`.
4. **Deckung prüfen:** `scripts/align_plate.py <real.png> <zeichnung.png> <zeichnung_aligned.png> --check vergleich.jpg` – richtet per Homographie aus und misst Kantendeckung gesamt und in der schwächsten von 9 Rasterzellen. Abnahme: gesamt ≥ 0,60 **und** schwächste Zelle ≥ 0,45. Die Zellprüfung ist nötig, weil ein dominanter Bereich (Zaun) einen fehlenden Bildteil (Brücke) sonst überdeckt. Danach `vergleich.jpg` ansehen: klar als Zeichnung erkennbar (sonst AIV-001 verletzt), keine Fantasieschrift (TEXT-09), Kleidung passt zur Szene.
5. **Bewegung in der Zeichnung** (falls die Figur noch etwas tun soll): Figur per Bild-Edit in die ausgerichtete Platte setzen, erneut `align_plate.py` (Hintergrund darf sich nicht verschieben), dann Bild-zu-Video (Kling) mit Startbild = Platte mit Figur, **Endbild = ausgerichtete Platte**, eine Handlung, „Static camera“. Letztes Bild des Clips nochmals mit `align_plate.py` gegen die Platte prüfen.
6. **Look und Farbangleichung.**
   - Look-LUT: `assets/look_paprika_kino_sonne_v5.cube` (Standard Paprika Rider: ca. 20 % heller, Schatten leicht petrol, Lichter warm). Eigene Looks aus einer ffmpeg-Kette backen: `scripts/make_look_lut.py out.cube --chain "<kette>"`.
   - Pro Einstellung eine Primärkorrektur, wenn Bereiche zu dunkel sind (Luma oben/unten von Zeichnung und gegradetem Realbild vergleichen, Ziel ±5 von 255).
   - Shot-Match der Zeichnung auf das fertig gegradete Realbild: `scripts/match_lut.py zeichnung_aligned.png real_graded.png match.cube --strength 0.8` – Abnahme ΔE der Mittelfarbe ≤ 5.
7. **Übergang rendern:**
   ```
   python3 -I scripts/transition.py <gezeichnet.mp4> <real.mp4> out.mp4 --real-in <s> --real-out <s> \
     --hold 4.0 --dur 3.0 --soft 0.3 --style paint --freeze \
     --lut <konvertierung.cube> --lut-mix 1.0 --primary "<kurve>" --look <look.cube> --drawn-lut <match.cube> \
     --size 1920x1080 --finish --vignette "PI/9"
   ```
   `--freeze` hält das echte Bild während der 3 s still und lässt es danach ab `--real-in` laufen – nötig, sobald die Kamera vor Ende der Blende losfährt. Bei statischem Realbild an derselben Stelle kann man nach der Blende unsichtbar auf eine spätere ruhige Stelle springen (Bilder identisch).
8. **Abnahme messen:** Dauer und Auflösung (`ffprobe`), Bilder vor/in/nach der Blende als Kontaktbogen ansehen, ΔE der Mittelfarbe kurz vor gegen kurz nach der Blende (Ziel ≤ 5), Luma-Unterschied. Zahlen in Changelog/Bericht schreiben.

## Real → Zeichnung
Gleiche Schritte gespiegelt: Platte aus dem **letzten** ruhigen Realbild, Übergang mit vertauschten Rollen (Realclip zuerst, dann gehaltene Platte, dann gezeichneter Clip mit Startbild = Platte).

## Bewegte Übergänge (Wunsch Akos, noch Pilot)
Wenn die Bewegung durch den Übergang laufen soll (Radfahrt, fliegende Drohne), ist ein Standbild falsch. Plan: 2–3 s vor dem Realabschnitt **vorzeichnen** (bzw. danach nachzeichnen) – zwei deckungsgleiche gezeichnete Schlüsselbilder am Anfang und Ende des Abschnitts, die Zeichnung per optischem Fluss aus dem echten Clip Bild für Bild mitbewegen (beide Schlüsselbilder vor- bzw. rückwärts übertragen und überblenden), dann die Malflecken-Blende in der Bewegung. Kosten 0,15–0,30 USD je Übergang. Erst als Pilot mit Abnahme durch Akos, dann in diesen Skill übernehmen.

## Regeln aus dem Projekt
- Gezeichnetes muss klar als Zeichnung erkennbar sein und wird als „Rekonstrukció“ gekennzeichnet (AIV-001). Eine fast fotografische Platte ist kein guter Übergang, sondern eine Täuschung.
- Nur Personen mit Einwilligung als Bildreferenz an Generatoren (Akos ja, Dritte nein, AIV-003). Keine Marken-, Personen- oder Studionamen in Prompts (AIV-004).
- Vor jedem bezahlten Aufruf Kostendeckel prüfen; Takes nie überschreiben, SHA-256 protokollieren (AIV-002, AIV-006).
- Proxies vor Verwendung auf lesbare Länge prüfen (abgeschnittene Downloads melden falsche Dauer): gezählte Bilder / Bildrate.

## Referenzen
- `references/fallen.md` – Fehler, die tatsächlich passiert sind, mit Ursache und Gegenmittel; Prompt-Vorlagen.
- `references/davinci.md` – Node-Aufbau in DaVinci Resolve für denselben Look.
