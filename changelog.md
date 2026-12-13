# Changelog paprikarider/indonesien-2018

- 2026-12-11T20:14:20Z · Projektordner angelegt (Modus documentary).

## 2026-12-11 – Wiederaufbau nach Rechnerwechsel, Skill geprüft mit skillevaluator und skill-inspector
- Projekt neu angelegt (lia-video-standard new_project.py), Repo-Struktur ohne Rohmaterial (.gitignore).
- Skripte neu: align_plate, transition, match_lut, make_look_lut, drehbuch2storyboard, check_sources, album_fetch (mit Fehlerbehandlung, Fehlerpfade getestet).
- DJI-D-Log-LUT neu geladen (sha256 7f6aa2…a92b identisch); Look `look_paprika_kino_sonne_v5.cube` aus gespeicherter Kette neu gebacken (mittlere Änderung 0,0557, max 0,200 – identisch).
- Album: Index 290 Einträge, 290 Fotos neu geladen; Videos laden im Hintergrund.
- Skill `zeichnung-real-uebergang` v1.1.0 im Repo unter `skills/`:
  - skillevaluator 1.4.0 `tier1 --no-llm`: erst FAIL (Python-Bytecode im Skill = 9× HIGH Supply Chain; Qualität 79,5 C), nach Korrektur PASSED, Qualität 88,0 B (Correctness 80, Discoverability 95, Reliability 85, Efficiency 100). Publication INCOMPLETE, weil Tier 2/3 nicht liefen (kein Provider-Schlüssel, kein Docker).
  - skill-inspector / SkillSpector 2.13.7: erst 36/100 CAUTION (Mixed-Script durch „Delta“-Zeichen, fehlende Tool-Deklaration), danach 15/100 LOW SAFE; verbleibend 4× MEDIUM subprocess (ffmpeg/ffprobe mit Argumentliste, ohne Shell) – begründet.
  - Berichte in `09_review/skill-pruefung/`.

## 2026-12-12 – Repo angelegt, Konzept wiederhergestellt
- Repo `redpillcoders/paprika-film-indonesien-2018` (privat, von Akos angelegt) angebunden und gepusht.
- Aus dem Gesprächsverlauf wiederhergestellt: konzept.md (Entwurf 2, Zielzeit 30 min, 14 offene Fragen), drehbuch.md (Entwurf 2 chronologisch, 103 Takte, 14:50, 32 % gezeichnet – identisch mit Stand 21.11.), aussagen.md (A-01…A-38), stil_zeichnung.md mit Übergangsregel, szenenkatalog.md; storyboard.md/clipliste.md neu erzeugt.
- scripts/check_beats.py ins Projekt übernommen (Exit 0). README.md als Einstieg für Reviews (Gemini), CLAUDE.md als Projektkarte.
- album_index.json nicht ins Repo (enthält Freigabe-Links zu den Album-Fotos).

## 2026-12-12 – Prolog Kuala Lumpur → Flug → Banda Aceh, Master-Stil
- Master-Stil festgelegt (Akos): realistischer European Graphic Novel / Ligne claire, Bewegung schon vor dem Morph (`stil_zeichnung.md`); alter Look als abgelöst markiert.
- Aussagen A-39 (Space Hostel, Chinatown = Istanbul/Peking/Bangkok) und A-40 (allein an der Bar mit Bier), Quelle Chat 2026-12-12.
- Drehbuch: neue Takte 1.4a Chinatown bei Nacht, 1.6a Allein an der Bar, 1.11 Anflug auf Sumatra [FRAGE Fensterplatz]; 2.3 um Pilot-Variante 2,5-s-Morph ergänzt.
- drehbuch2storyboard: 106 Takte, 15:12, Animation 34 %, 40 Clips (30 neu); check_beats Exit 0.
- Generierung nicht gestartet: Atlas-Guthaben 0,00 USD, Budgetfreigabe Kapitel 1/2 offen; Proxy 20180531_131049 nicht lokal.

## 2026-12-12 – Komplette Medienlisten, Originale aus dem Album
- Akos: Medien bleiben in Google Fotos, nichts kopieren. Leere Drive-Ordner 01–03 in den Papierkorb (nur LUT-Ordner bleibt).
- scripts/medienliste.py: alle 290 Album-Einträge als Listen (86 Videos, 64,5 min; 204 Fotos; 47 im Drehbuch verwendet) – medienliste_videos.md, medienliste_fotos.md, medienliste.csv.
- album_fetch.py: --original (Fotos =d, Videos =dv) und --only-file; getestet: Foto 4928×3264, Nikon-Video 1920×1080 bei ca. 20 Mbit/s.
- IST-ZUSTAND.md: Speicherorte und Ladebefehle für neue Sessions.

## 2026-12-12 – Sumatra-Karte: Route, Grundkarte, Animations-Baukasten
- `05_proxies/route_sumatra.gpx` (Akos, ridewithgps-Route 58100659, geplant, nicht aufgezeichnet): 40.833 Punkte, 1.316 km, Banda Aceh → Medan; Höhenmeter laut App 18.000 (eigene Glättung 13.800, hängt vom Fenster ab).
- `scripts/karte_basis.py`: maßstabsgetreue Grundkarte (Web-Mercator, 2816×1584, 0,36 km/px, Natural Earth 10m, gemeinfrei) + Route in Pixeln → `05_proxies/karte/karte.json`, `basis.png`. Route liegt zu 97,3 % auf Land; Rest = Fähre Tobasee (km 1083–1093) und Küstenungenauigkeit bis ca. 3,5 km.
- `scripts/karte_anim.py` + `06_storyboard/karte_stops.json`: je Station `<id>_in.mp4` (Linie → Pin → Name → Foto-Kärtchen → Fahrt ins Foto, letztes Bild = Foto) und `<id>_out.mp4` (aus dem Foto zurück auf die Karte); Vorspann Flugbogen Kuala Lumpur → Banda Aceh. Technikprobe 68 s, 1080p/25, Render 79 s. Fotos fehlen noch (Platzhalter).
- Schrift Barlow Condensed (OFL) in `assets/fonts/`.
- Offen: Nachzeichnung der Grundkarte im Master-Stil (Atlas, Angebot 0,072 USD, nicht bestätigt), Deckungsprüfung gegen `basis.png`, Karten-Takte ins Drehbuch, Fotos je Station.
- Nachtrag: Album von der Session aus erreichbar; Proxy `20180531_131049` (1280×720, 23,976 fps, 84,4 s) und 290 Foto-Vorschauen lokal geladen. Stationsfotos vorläufig gesetzt (`karte_stops.json`): Banda Aceh 20180531_111434, Bireuen 20180603_083015 (Pidie-Gegend), Takengon 20180609_114823, Ketambe 20180616_101253, Toba 20180628_090421; Barus/Sibolga und Medan ohne Albumfoto. Technikprobe v002 (68,2 s).
- Übergang 2.3: Realbild 0 s gezogen (mit DJI-LUT), als Vorlage bei Atlas; Angebot Nachzeichnung 0,061 USD nicht bestätigt.
- Hinweis: Repo ist laut GitHub **öffentlich** (IST-ZUSTAND nennt es privat) – Akos entscheidet.

## 2026-12-12 – Sumatra-Karte v003: gezeichnete Topografie, lebendige Karte, Flug ins Foto
- Rückmeldung Akos: Karte gut, aber mehr Topografie/Berge, „ruhig gezeichneter“ (Vorlagen: Geländekarte, Wanderkarte mit Höhenlinien), Inselname längs der Insel, Mini-Palmen, leichte Wellen, Wahrzeichen (Moschee Banda Aceh), Kamera fliegt in die Stadt zum Foto statt Foto zur Kamera.
- `karte_basis.py` neu: echtes Höhenmodell (Terrarium-Kacheln Zoom 9, 126 Stück, nicht im Repo), flache Höhenstufen cremefarben→grün→ocker→braun, Höhenlinien 250/1000 m als Tuschelinien, Schummerung in drei Tönen, Meer in Tiefenstufen mit Gradkreuzen, Küstenkontur, Seen (Toba mit Samosir aus Natural Earth, Uferkorrektur entlang der Route), „SUMATRA“ als echte Schrift (Crimson Text, OFL) längs der Insel. Ausgabe `05_proxies/karte/topo.png` + `karte.json` (342 Palmen, 742 Wellen, 7 Gipfel). Route auf Land 99,5 % (Rest = Fähre). Bildmodell für die Karte nicht nötig, Atlas-Angebot zurückgezogen.
- `karte_anim.py` neu: Wellen und Palmen animiert, Gipfelzeichen, Wahrzeichen (moschee, batakhaus; `wahrzeichen` in `karte_stops.json`), Foto-Kärtchen liegt fest auf der Karte, Zoomflug bis das Foto das Bild füllt (letztes Bild = Foto). Technikprobe v003: 79,4 s, 1080p/25, Render 2 min.

## 2026-12-13 – Wahrzeichen, Videomodell HappyWan
- Karte: Wahrzeichen nach Wahl Akos – Takengon Kaffeebohnen, Ketambe Orang-Utan, Sibolga Surfer, Medan Große Moschee (Masjid Raya Al-Mashun, aus seinem Maps-Link); Technikprobe v004 (79,4 s).
- `stil_zeichnung.md`: Abschnitt Videomodell – HappyWan als Hauptmodell (IDs, Parameter, Auflösung, Ton, Kosten), Seedance/Kling nur als Ausweichmodelle.
- Angebot Chinatown-Animation 1.4a (HappyWan image-to-video, 720p, 8 s, ohne Ton): 0,72 USD, nicht bestätigt.
- Surfer Sibolga größer (48 px), dunklere Welle, weiße Gischt, gelbes Brett; `wahrzeichen_breite` je Station. Technikprobe v005.
- Chinatown 1.4a animiert (HappyWan, 720p, 8 s, 0,72 USD): Take 1 vorläufig abgenommen. Prolog bisher 0,756 von 5,00 USD.
- Chinatown 1.4a Take 1 von Akos abgenommen; Drehbuch 1.4a auf (fertig) und tatsächliche Bewegung angepasst.
- Keyframes Bar (il-01k) und Flugzeugfenster (il-01l) sowie Übergangsplatte Schiff erzeugt (zusammen 0,133 USD). Platte: Kantendeckung 0,95 gesamt / 0,90 schwächste Zelle (Schwelle 0,60/0,45) → OK. Prolog bisher 0,889 von 5,00 USD. HappyWan-Angebote: Bar 8 s 0,72, Fenster 6 s 0,54, Übergang 3 s (image = Platte, last_image = Realbild) 0,27 USD – nicht bestätigt.
- Korrektur Akos: Bar war eine offene Straßenbar (A-42), kein Pub. Keyframe il-01k Take 1 verworfen; die darauf gestartete Animation (HappyWan, 8 s) ist nicht verwendbar. Drehbuch 1.6a neu beschrieben, neues Keyframe-Angebot 0,036 USD. Animationen Anflug und Übergang laufen (Predictions 6404c101…, b80a14cb…).
- Karte: Kuala Lumpur mit Zwillingstürmen bei Nacht als Wahrzeichen (Wunsch Akos); Vorspann `00_flug` beginnt jetzt bildfüllend mit dem Türme-Bild (`flug.foto`, noch Platzhalter), fährt heraus auf die Karte, Flugbogen, hinein nach Banda Aceh (7,8 s). Drehbuch 1.10 angepasst (8 s, il-01m [neu]). Keyframe-Angebot Türme 0,036 USD offen.
- Anflug 1.11 animiert (HappyWan 720p, 6 s, 0,54 USD), vorläufig abgenommen.
- Übergang 2.3 als Morph (HappyWan, image = Platte, last_image = Realbild, 3 s, 0,27 USD): letztes Bild gegen Realbild Versatz 0,03 px, Delta E 1,4, mittlere Abweichung 4,6/255 – keine Geometriedrift, Ausweichmodell nicht nötig.
- Prolog-Kosten bisher 2,419 von 5,00 USD (davon 0,756 für die verworfene Pub-Fassung der Bar).
- Türme-Bild il-01m (0,036 USD) erzeugt und als `flug.foto` gesetzt; Vorspann neu gerendert. Angebote Kartenbilder Medan (Große Moschee) und Sibolga (Küste mit Surfer) je 0,036 USD offen. Prolog 2,455 von 5,00 USD.
- Kartenbilder Medan (Große Moschee) und Sibolga (Bucht mit Surfer) erzeugt, je 0,036 USD (Kapitel Sumatra-Karte, `08_vfx/karte/`), als Stationsfotos gesetzt. Akos hat 7 Fotos geschickt (lokal `00_brief/referenzen/google_photos/chat_2026-12-13/`, nicht im Repo): Bireuen-Kärtchen jetzt Moschee At-Taqarrub Trienggadeng mit Reiserad; Bambusbrücke (Drohne), LED-Käfer bei Nacht, Marlin-Statue Cikembulan (2×), Kamojang Hill Bridge = Java, für spätere Kapitel; Kiosk mit Kindern: Ort offen, erkennbare Minderjährige (Rechte klären). Technikprobe v006.
- Antworten Akos zu den 7 Fotos (13.12.): Moschee Trienggadeng = Kärtchen Bireuen (bleibt). Kiosk mit Kindern = Sumatra, Aceh (genauer Ort offen). Bambusbrücke (Drohne) = Sumatra (Ort offen). LED-Käfer, Marlin-Statue, Kamojang Hill Bridge: Akos sagt Sumatra – die Schilder im Bild sagen „Cikembulan Pass“ und „Kamojang Hill Bridge“, beides Westjava (Pangandaran bzw. Garut) → [FRAGE], nicht in die Sumatra-Karte übernommen.
- Zuordnung geklärt (Akos 13.12. + Album): Kamojang Hill Bridge, Marlin-Statue Cikembulan und LED-Käfer = Java. Bambus-Hängebrücke ebenfalls Java: dieselbe Brücke ist im Album am 27./28.07.2018 gefilmt (20180727_144724 … 20180728_131823), einen Tag nach „Südjava, Strand“ (26.07.). Alle vier für das Java-Kapitel aufgehoben, nicht auf der Sumatra-Karte. Die 7 Fotos tragen keine Aufnahmedaten (EXIF leer). Kiosk mit Kindern: Aceh, Ort offen.
- Bar 1.6a Keyframe Take 2 (Straßenbar, 0,036 USD) von Akos abgenommen. Angebot Animation HappyWan 720p 8 s geholt.
- Bar 1.6a animiert (HappyWan 720p, 8 s, 0,72 USD), Take 2 vorläufig abgenommen. Drehbuch: il-01k und il-01l auf (fertig).
- **Prolog-Rohschnitt v001** (`scripts/prolog_rohschnitt.sh`): Chinatown → Bar → Türme/Karte → Anflug → Übergang (auf 2,5 s gestaucht) → Schiff real 0–55 s; 87,2 s, 1280×720, 24 fps, stumm, „Rekonstrukció“ auf den gezeichneten Szenen. Naht Übergang→Real: Versatz 0,05 px, Bildsprung ohne Blende 5,1/255, mit 6 Bildern Überblendung 2,2/255.
- Prüfungen: drehbuch2storyboard 106 Takte, 15:13; check_beats Exit 0; check_sources meldet fehlende Proxies (nur 20180531_131049 ist lokal geladen) – kein Fehler im Drehbuch.
- Prolog-Kosten 3,211 von 5,00 USD.
