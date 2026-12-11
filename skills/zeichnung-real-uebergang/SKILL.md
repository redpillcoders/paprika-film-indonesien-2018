---
name: zeichnung-real-uebergang
description: 'Use when a drawn or animated shot must dissolve into real footage (or back): exact traced plate, alignment check, shot-match colour, slow paint-blot dissolve, cinematic grade as ffmpeg and DaVinci .cube. Also for match cuts that jump or ghost, Zeichnung wird echt, Uebergang Animation zu Real.'
allowed-tools: Bash(python3:*) Bash(ffmpeg:*) Bash(ffprobe:*) Read Write
metadata:
  author: Paprika Rider / Akos (Projekt Indonesien 2018)
  version: 1.1.0
  tags: [video, transition, animation, color-grading, davinci-resolve, ffmpeg, documentary]
---

# Übergang Zeichnung und Realaufnahme

## Purpose
Der Zuschauer sieht dieselbe Stelle erst gezeichnet, dann löst sich die Zeichnung in Malflecken auf und darunter liegt die echte Aufnahme, ohne Ruck in Geometrie, Farbe oder Helligkeit. Referenz: Kraftwerksschiff Banda Aceh (Paprika Rider, Indonesien 2018), von Akos als Standard für alle Übergänge festgelegt.

Eine Überblendung verzeiht nichts. Liegt die Zeichnung ein paar Pixel daneben, entstehen Doppelkonturen. Ist sie heller, kälter oder satter als das gegradete Realbild, springt das Bild. Bewegt sich die echte Kamera während der Blende, die Zeichnung aber nicht, reißt die Illusion. Jeder Schritt unten beseitigt eine dieser Fehlerquellen und hat eine Messung als Abnahme.

## Prerequisites
- ffmpeg 6 oder neuer (Filter xfade, lut3d, huesaturation, haldclutsrc).
- Python 3.10+ mit `opencv-python-headless` und `numpy`; Skripte immer mit `python3 -I` starten.
- Hersteller-LUT für das Log-Profil der Kamera. DJI Mavic Pro 1: offizielle Phantom-4-D-Log-LUT (gleiche Kurve), Bezug und Prüfsumme in `references/davinci.md`.
- Für neue Zeichnungen: Zugang zu einem Bildmodell mit Bildreferenz (erprobt: `google/gemini-3.1-flash-image` über OpenRouter) und für Bewegung ein Bild-zu-Video-Modell mit erstem und letztem Bild (erprobt: Kling). Ohne diese Zugänge laufen nur Prüfung, Grade und Render.

## Scripts
| Skript | Zweck | Abnahme |
|---|---|---|
| `scripts/align_plate.py <real.png> <zeichnung.png> <out.png> [--check v.jpg]` | richtet die Zeichnung per Homographie aus, misst Kantendeckung | gesamt ≥ 0,60 und schwächste Rasterzelle ≥ 0,45 (Exit 0) |
| `scripts/match_lut.py <zeichnung.png> <real_graded.png> <match.cube> [--strength 0.8]` | Shot-Match der Zeichnung auf das gegradete Realbild | Delta E der Mittelfarbe ≤ 5 |
| `scripts/make_look_lut.py <out.cube> --chain "<ffmpeg-Kette>"` | backt einen Look als 33er-LUT für ffmpeg und Resolve | mittlere Änderung > 0,05, sonst wirkt der Look kaum |
| `scripts/transition.py <gezeichnet.mp4> <real.mp4> <out.mp4> …` | rendert Halt, Malflecken-Blende, Grade und Filmfinish | Dauer und Auflösung per ffprobe, Delta E vor/nach Blende ≤ 5 |

## Instructions
1. **Übergangspunkt wählen.** Im Realclip eine Stelle suchen, an der die Kamera mindestens so lange ruhig steht, wie die Blende dauert (3 s), oder die man einfrieren kann. Bewegung messen:
   `ffmpeg -i clip.mp4 -t 10 -vf "scale=320:-1,tblend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-" -f null -` – Werte unter etwa 1 bedeuten Stillstand.
2. **Realbild am Übergangspunkt grade-nah ziehen** (Log nach Rec.709 mit der Hersteller-LUT). Dieses Bild ist die Vorlage für die Zeichnung.
3. **Deckungsgleiche Nachzeichnung erzeugen.** Nur das Realbild als Referenz geben, den Stil ausschließlich im Text beschreiben, ausdrücklich „exact tracing, keep every object at exactly the same position“ verlangen und die markanten Objekte aufzählen. Prompt-Vorlagen: `references/fallen.md`.
4. **Deckung prüfen** mit `align_plate.py` und `--check`. Die Zellprüfung ist nötig, weil ein dominanter Bereich (z. B. ein Zaun) einen fehlenden Bildteil sonst überdeckt. Danach das Vergleichsbild ansehen: klar als Zeichnung erkennbar, keine Fantasieschrift, Kleidung passt zur Szene. Fällt die Prüfung durch, neuen Take erzeugen statt überblenden.
5. **Bewegung in der Zeichnung** (falls die Figur noch etwas tun soll): Figur per Bild-Edit in die ausgerichtete Platte setzen und erneut prüfen. Dann Bild-zu-Video mit Startbild = Platte mit Figur und **Endbild = ausgerichtete Platte**, eine Handlung, „Static camera“. Das letzte Bild des Clips noch einmal mit `align_plate.py` gegen die Platte prüfen.
6. **Look und Farbangleichung.**
   - Look-LUT `assets/look_paprika_kino_sonne_v5.cube` (Standard Paprika Rider: etwa 20 % heller, Schatten leicht petrol, Lichter warm).
   - Wenn Bereiche zu dunkel sind, eine Primärkorrektur nur für diese Einstellung: Luma oben und unten von Zeichnung und gegradetem Realbild vergleichen, Ziel ±5 von 255.
   - Shot-Match der Zeichnung auf das fertig gegradete Realbild mit `match_lut.py`.
7. **Übergang rendern** mit `transition.py` (siehe Beispiel). `--freeze` hält das echte Bild während der Blende still und lässt es danach laufen. Das ist nötig, sobald die Kamera vor Ende der Blende losfährt.
8. **Abnahme messen:** Dauer und Auflösung per `ffprobe`, Kontaktbogen vor, in und nach der Blende ansehen, Delta E der Mittelfarbe kurz vor gegen kurz nach der Blende (Ziel ≤ 5), Luma-Unterschied. Die Zahlen in Bericht oder Changelog schreiben.

**Real zu Zeichnung:** gleiche Schritte gespiegelt. Platte aus dem letzten ruhigen Realbild, Realclip zuerst, dann gehaltene Platte, dann der gezeichnete Clip mit Startbild = Platte.

**Bewegte Übergänge (Pilot, noch nicht erprobt):** Soll die Bewegung durch den Übergang laufen (Radfahrt, fliegende Drohne), 2–3 s vor dem Realabschnitt vorzeichnen (oder danach nachzeichnen). Zwei deckungsgleiche gezeichnete Schlüsselbilder am Anfang und Ende des Abschnitts, die Zeichnung per optischem Fluss aus dem echten Clip Bild für Bild mitbewegen, dann die Malflecken-Blende in der Bewegung. Kosten etwa 0,15–0,30 USD je Übergang. Erst als Pilot mit Abnahme durch Akos.

## Examples
Pilot Kraftwerksschiff (15 s, 1080p, Ergebnis Delta E über die Blende 2,3):
```bash
python3 -I scripts/align_plate.py real_0s.png platte.png platte_aligned.png --check vergleich.jpg
python3 -I scripts/match_lut.py platte_aligned.png real_graded.png match.cube --strength 0.8
python3 -I scripts/transition.py gezeichnet.mp4 drohne.mp4 uebergang.mp4 --real-in 1.8 --real-out 7.76 \
  --hold 4.0 --dur 3.0 --soft 0.3 --style paint --freeze \
  --lut dji_mavicpro1_dlog_to_rec709.cube --lut-mix 1.0 \
  --primary "curves=master='0/0.03 0.15/0.22 0.4/0.48 0.8/0.78 1/0.97'" \
  --look assets/look_paprika_kino_sonne_v5.cube --drawn-lut match.cube \
  --size 1920x1080 --finish --vignette "PI/9"
```
Eigenen Look backen: `python3 -I scripts/make_look_lut.py look.cube --chain "$(cat assets/look_paprika_kino_sonne_v5.chain.txt)"`.

## Limitations
- Erprobt nur für Standbild-Übergänge mit ruhiger oder eingefrorener Kamera. Bewegte Übergänge sind ein Plan, kein geprüfter Ablauf.
- Die Malflecken-Maske ist ein Rechenausdruck je Pixel: 4 s Blende in 1080p brauchen etwa 8 min Renderzeit.
- Die Deckungsprüfung misst Kanten. Sie erkennt fehlende oder verschobene Objekte, nicht aber falsche Farben oder Schrift; dafür bleibt der Blick auf das Vergleichsbild nötig.
- Look und Primärkurve sind auf DJI-Mavic-Pro-1-D-Log und das Licht in Sumatra abgestimmt; andere Kameras brauchen ihre eigene Konvertierungs-LUT und eine neue Primärkorrektur.
- Die Look-LUT ist ein Asset (über 64 KB), sie wird angewendet, nicht gelesen.

## Troubleshooting
| Symptom | Ursache | Gegenmittel |
|---|---|---|
| Zeichnung zeigt fremde Bildteile | zweites Referenzbild als Stilvorlage | nur das Realbild als Referenz, Stil im Text |
| Prüfung „OK“, aber ein Bildteil fehlt | globale Deckung von einem Bereich dominiert | Wert der schwächsten Rasterzelle beachten |
| Platte deckungsgleich, aber fast ein Foto | älteres Bildmodell stilisiert kaum | neueres Modell, Stilwörter verstärken |
| Farb- oder Helligkeitssprung in der Blende | Zeichnung nicht an das Grade angeglichen | `match_lut.py`, Primärkorrektur nur fürs Realbild |
| Doppelkonturen durch Bewegung | Kamera fährt während der Blende los | `--freeze` oder Blende früher enden lassen |
| Skript bricht mit „nicht lesbar“ ab | Pfad falsch oder Datei abgeschnitten | Pfad prüfen; Videos auf lesbare Länge prüfen (Bilder / Bildrate) |

Weitere Fälle mit Messwerten: `references/fallen.md`. DaVinci-Node-Aufbau: `references/davinci.md`. Herkunft und Prüfstand: `references/source.md`.

## Regeln aus dem Projekt
- Gezeichnetes muss klar als Zeichnung erkennbar sein und wird als „Rekonstrukció“ gekennzeichnet (AIV-001). Eine fast fotografische Platte wäre eine Täuschung.
- Nur Personen mit Einwilligung als Bildreferenz an Generatoren (Akos ja, Dritte nein, AIV-003). Keine Marken-, Personen- oder Studionamen in Prompts (AIV-004).
- Vor jedem bezahlten Aufruf den Kostendeckel prüfen; Takes nie überschreiben, SHA-256 protokollieren (AIV-002, AIV-006).
