# Fallen und Gegenmittel (gemessen am Pilot Kraftwerksschiff, 2026-11-20/21)

| Symptom | Ursache | Gegenmittel |
|---|---|---|
| Zeichnung zeigt fremde Bildteile (Schiff aus anderem Winkel, Brücke fehlt) | Zweites Referenzbild als „Stilvorlage“ – das Modell übernimmt dessen Inhalt | Nur das Realbild als Referenz, Stil im Text |
| Deckungsprüfung „OK“, obwohl ein Bildteil fehlt | Globale Kantendeckung wird vom Zaun dominiert | `align_plate.py` mit schwächster Rasterzelle ≥ 0,45 |
| Platte deckungsgleich, aber fast ein Foto | `gemini-2.5-flash-image` stilisiert bei Strukturtreue kaum, auch nicht im zweiten Durchgang | `google/gemini-3.1-flash-image` (≈ 0,068 USD) |
| Lokaler Toon-/Posterize-Filter | fleckig, Farben kippen (Rot wird lila) | nicht für Übergänge verwenden |
| Fantasieschrift auf Schildern/Mülleimern | Bildmodell erfindet Beschriftung | Retusche-Edit „remove all lettering … change nothing else“, danach erneut `align_plate.py` |
| Figur unpassend gekleidet (Hoodie in 32 °C) | Figurenblatt aus anderer Szene | Kleidung im Prompt festlegen (Kurzarm-Trikot, Shorts) |
| Kling-Clip endet verschoben | Startbild unausgerichtet (andere Größe als Endbild) | Start- und Endbild beide aus `align_plate.py` (gleiche Auflösung) |
| Helligkeitssprung in der Blende | Realbild nach Look in Schatten dunkler als Zeichnung | Primärkurve nur fürs Realbild, Luma oben/unten vergleichen |
| Farbsprung (Delta E 16) | Zeichnung kühler/satter als Grade | `match_lut.py` Stärke 0,8 → Delta E ≤ 5 |
| Look kaum sichtbar | Zu kleine Werte nach kontrastreicher Hersteller-LUT | Kanalkurven je R/G/B statt nur colorbalance; Wirkung messen (mittlere Änderung der LUT > 0,05) |
| Look „zu dunkel/zu kalt“ (Kunde) | Petrol-Look v3 | Sonne-Look v5: +20 % Luma, Lab b* von −7 auf −1, Kontrast erhalten; zu viel (v4 +31 %) wirkt milchig |
| Vignette frisst das Bild | `vignette=PI/5` | `PI/9` |
| Kamera fährt in der Blende los, Zeichnung steht | Drohne steigt ab 2,5 s | `--freeze` oder Blende vorher beenden; bewegter Übergang siehe SKILL.md |
| Rohfilm kürzer als geplant, Untertitel laufen nach | abgeschnittene Proxies (Container-Dauer stimmt nicht) | lesbare Länge = gezählte Bilder / Bildrate |
| Render dauert ~8 min für 4 s Blende in 1080p | xfade-Ausdrucksmaske wird je Pixel ausgewertet | Maske vorberechnen (offen, Iteration 2 des Skills) |
| Projektordner nach Wechsel des Cloud-Rechners weg | nur lokal gespeichert | Projekt-Repo, nach jedem Arbeitsschritt committen und pushen |

## Prompt-Vorlage Platte
„Repaint this photo as a frame from a hand-painted 2D animated feature film, as an exact tracing: every object keeps exactly its position, size and perspective (<markante Objekte aufzählen>). Do not move, add or remove anything, same framing. Painting style: confident dark ink contour lines, flat painted colour fields, simple two-tone cel shadows, painted foliage shapes, no photographic texture or noise – it must read unmistakably as a drawing. Natural daylight colours, light warm retro touch. No text, no letters, no logos.“

## Prompt-Vorlage Figur einsetzen
„Add the man from the second reference image (same face, hair and body) into the first image: <Position, Pose>. <Kleidung passend zur Szene>. Keep everything else in the first image exactly identical – same framing, same position of every object, same drawing style and colours. No text, no letters, no logos.“

## Bild-zu-Video (erster/letzter Frame)
Handlung in einem Satz, „Static camera, locked off, no zoom.“, 5 s, ohne Audio, `data_collection: deny`.
