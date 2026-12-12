# Konzept – Indonesien 2018 (Entwurf 2, Stand 2026-11-21; wiederhergestellt 2026-12-12)
Status: zur Freigabe durch Akos (Konzept-Gate). Vorgänger Entwurf 1 (30 min, Neon-Look, Cold Open) überholt.
Grundlage: lia-video-standard (Modus documentary, `workflows/storyboard.md`), Regeln AIV-001…014, Erzähl-Skills video-storytelling, paprika-voiceover, cinematic-dramaturgy.
Zielzeit **30:00 ±10 %** (Entscheidung Akos 21.11.; vorher Annahme 20 min). Animation **≤ 40 %** (≤ 12:00). Produktion Kapitel für Kapitel, Budget je Kapitel (Akos).

## Form (entschieden)
Hybrid. Gezeichnet wird, was keine Kamera gesehen hat oder was in Akos passiert (Entscheidung, Nacht, Gefahr, Gespräch). Real ist, was die Welt zeigt (Landschaft, Straße, Drohne, Menschen vor der Kamera).
Signatur: Ein Ort kommt gezeichnet an und löst sich in Malflecken in die echte Aufnahme desselben Ortes auf (Erinnerung → Beweis). Erprobt am Kraftwerksschiff Banda Aceh, von Akos als Standard für alle Übergänge festgelegt („Das können wir behalten für immer“). Regeln: `stil_zeichnung.md`, Ablauf: Skill `skills/zeichnung-real-uebergang`.
Look Zeichnung (entschieden 20.11.): filmisch gezeichnet, leichter Retro-Ton; Dschungel sieht nach Dschungel aus, Kuala Lumpur als weißes Kapselhostel mit blau-violettem Licht.
Look Realbild (entschieden 21.11.): Sonne-Look v5, ca. 20 % heller und wärmer als der erste Petrol-Look (`07_grade/luts/look_paprika_kino_sonne_v5.cube`).
Erzählweise (entschieden 21.11.): chronologisch, kein Cold Open („Wir fangen nicht in der Mitte an“). Der Bienenangriff kommt an seiner Stelle in Kapitel 4, aus Akos' Augen.
Bewegung: jede gezeichnete Einstellung als Bild-zu-Video-Clip (eine Handlung je Clip, AIV-011); Standbild nur für Karten und Titel.

## Pass 1 – die Geschichte
| Frage | Antwort | Quelle |
|---|---|---|
| Frage des Films | „Tényleg örülnek nekem, vagy itt mindenki mosolyog?“ (Freuen sie sich wirklich, oder lächelt hier jeder?) | A-07 |
| Einstieg | chronologisch in Kuala Lumpur, Frage „Wohin als Nächstes?“ | Akos 21.11. |
| Person | Akos, Radfahrer mit Laptop, programmiert unterwegs für Kunden | A-06 |
| Einsatz | erst die Reise, in Ketambe das Leben | A-09 |
| Plant | Bier allein an der Bar in Kuala Lumpur (Kapsel ohne Bier, Entscheidung Akos 12.12.) → Payoff: Avocado-Saft, das Ritual, das Indonesien ihm gegeben hat | A-40, A-35 |
| Plant 2 | „Geschoben habe ich nie“ (Sumatra, 20–25 %) → Payoff: 15 km Schieben im Vulkansand am Bromo | A-24, A-34 |
| Wendung | Bienen in Ketambe, Schock, Wochen mit Nachwirkung, Spritzen | A-09, A-10, A-30 |
| Uhr | Route auf der Karte, der Strich wächst von Banda Aceh bis Bromo | [FRAGE: Gesamtstrecke] |
| Payoff | Bromo im Morgenlicht, dann Unabhängigkeitstag (17.08.): ein Dorf feiert. Antwort aus einer Begegnung, nicht aus einem Satz | A-34, A-38 |

## Pass 2 – Kapitel (gemessen aus `drehbuch.md` mit `scripts/drehbuch2storyboard.py`)
Szene für Szene mit Bildinhalt, Clip-Handlung, Ton, Sprechtext und Quelle: **`drehbuch.md`**. Tabelle für Prüfung und Rohfilm: `storyboard.md` (erzeugt). Gezeichnete Clips: `clipliste.md` (erzeugt).

| # | Kapitel | Zeit | Dauer | davon gezeichnet | Kern |
|---|---|---|---|---|---|
| T | Titel | 0:00–0:10 | 0:10 | – | Titel und Hinweistafel „Rekonstrukció“ |
| 1 | Kuala Lumpur | 0:10–1:28 | 1:18 | 1:11 | Kapselhostel, Straßen, Markt, Laptop, Bier, Karton, unruhiger Flug, Kilometer Null nur auf der Karte |
| 2 | Banda Aceh | 1:28–2:46 | 1:18 | 0:20 | Taxifahrer, Übergang Zeichnung → echte Drohne am Schiff (fertig), blaues Hotel, Sonnenuntergang |
| 3 | Hochland Aceh | 2:46–5:44 | 2:58 | 0:55 | Reisfelder, Hitze, Chips-Dorf, Kaffee, Filmfrage über echtem Foto mit Einheimischen, Moschee-Nacht, Lehrer, Lut Tawar, O-Töne |
| 4 | Polizei, Fest, Ketambe | 5:44–9:04 | 3:20 | 1:08 | „Tiger und Schlangen“, Fleischverteilung, Dschungel real, Orang-Utans echt → Bienenangriff gezeichnet aus Akos' Augen, dann von außen, Nachwirkung |
| 5 | Toba | 9:04–10:25 | 1:21 | 0:24 | Spritzen, Fähre, „Pass auf, dass keine Leichen kommen“, Schwimmen, Batak-Haus mit Drohne |
| 6 | Java | 10:25–12:40 | 2:15 | 0:08 | lauter: Reisterrassen, Surfstrand, Felsinsel, Hängebrücke, leuchtende Kickbikes, Pickup nach Dieng; Dieng zu beschaffen |
| 7 | Bromo und Antwort | 12:40–14:50 | 2:10 | 0:38 | Nacht im Sand → Zelt im Morgenlicht, Unabhängigkeitstag, Avocado-Saft, letztes Bild; Material zu beschaffen |

**Summe 14:50, gezeichnet 4:44 (32 %).** Prüfung `scripts/check_beats.py`: Exit 0 (VO ≤ 2,2 Wörter/s, Frage in den ersten 15 s, 18 bewusste Stillen).

**Weg zu 30 Minuten:** Der jetzige Stand nutzt fast das ganze Album-Material (28.05.–28.07.2018). Die zweite Hälfte kommt aus dem Mac-Material (August: Dieng, Bromo, Karneval; Originale DSC/DJI in höherer Auflösung) und aus weiteren Erinnerungen (Interview). Das Drehbuch wird Kapitel für Kapitel erweitert; gestreckt wird nichts.

## Regeln für die Animation
- Akos immer aus seinem Figurenblatt; Rad: Stahl-Gravelrad mit Rennlenker (Salsa Fargo), im Prompt ohne Markennamen beschrieben.
- Reale Dritte (Ärztin, Imam, Polizisten, Hotelmann, Guide, Taxifahrer) ohne Ähnlichkeit, Ärztin nur Hände oder von hinten; Namen nur mit Einwilligung (AIV-003, `rights/`).
- Kennzeichnung: „Rekonstrukció“ 3 s am Beginn jeder gezeichneten Sequenz; Hinweistafel nach dem Titel; Hinweis in der YouTube-Beschreibung (AIV-001, AI Act Art. 50).
- Kein Ereignis zeigen, das nicht stattgefunden hat (Kilometer Null nur als Kartenpunkt).
- Thumbnails nur aus echten Frames.
- Bewegte Übergänge (Radfahrt in den Übergang hinein): 2–3 s vor dem Realclip vorzeichnen, Bewegung per optischem Fluss aus dem echten Clip übernehmen – geplant, Pilot steht aus.

## Mengen und Kosten (gemessen: 0,039–0,068 USD je Bild, 0,084 USD je Videosekunde)
| Posten | Menge | Kosten |
|---|---|---|
| Ausgegeben bis Übergang-Pilot (21.11.) | | 8,56 USD |
| Neue gezeichnete Einstellungen | 27 Startbilder × ca. 2,5 Takes | ca. 4,50 USD |
| Neue Clips (5 s, ca. 1,3 Versuche) | 27 × 6,5 s | ca. 14,50 USD |
| Übergangsplatten (3–4 weitere Übergänge) | | ca. 2 USD |
| **Summe Rest für 15 min** | | **ca. 21 USD** |
Hinweis: Die bereits erzeugten Takes (Kuala Lumpur, Ketambe, Schiff) gingen beim Rechnerwechsel am 11.12. verloren und sind nur in den gesendeten Rohfilmen erhalten; einzelne Neuerzeugungen kommen hinzu. Kostendeckel bisher 10 USD; Budget wird je Kapitel freigegeben.

## Offene Fragen – Verantwortlich Akos, vor dem Rohschnitt
1. ~~Zielzeit~~ → 30 min (entschieden 21.11.).
2. Budget für Kapitel 1 und 2 (ca. 4 USD für 5 neue Zeichnungen und Clips).
3. Material vom Mac: Dieng (DSC_20xx–21xx), Bromo (DJI_024x–0253, DSC_22xx, Zeltfoto), Karneval 17.08., letztes Foto 19.08.
4. Ende: die eine Begegnung am Schluss und dein Satz als Antwort auf die Frage des Films (7.12).
5. Ketambe: an welchem Tag (16. oder 18.06.)? Rückweg selbst gelaufen oder gestützt? Wo waren die Spritzen?
6. Moschee-Nacht: wie ging sie aus? Lehrer und Freund: Ort und Situation.
7. Kuala Lumpur: Was war „Rad fertig“? Name des Markts. Chips-Dorf: ungefährer Ort.
8. O-Töne 3.17 und 3.20 (Selfies am Zelt und in der Hitze): was sagst du dort? Ton brauchbar?
9. Einwilligungen oder Unkenntlichmachung: drei Männer (3.10), Polizei (4.1), Fleischverteilung (4.5), Lager (4.18), Kinder (4.22), Pangandaran (6.12), Karneval.
10. Zwischen Toba (29.06.) und Java (22.07.): wo warst du (Singkil, Medan), wie nach Java (Flug/Fähre)?
11. Bist du der Schwimmer im Java-Fluss (6.9)?
12. Titel des Films auf Ungarisch.
13. Fakt 2.4 „Zweieinhalb Kilometer von der Küste“: Quelle eintragen (vor dem Schnitt prüfen).
14. „Vier Monate in Indonesien“ (Interview) gegen Material 28.05.–Mitte August (ca. 2,7 Monate) – welcher Zeitraum stimmt?
