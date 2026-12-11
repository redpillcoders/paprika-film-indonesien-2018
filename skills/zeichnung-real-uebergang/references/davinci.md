# Grade „Paprika Kino Sonne v5“ – Anwendung in DaVinci Resolve
Stand 2026-11-21, Pilot `uebergang_schiff_kino_v004.mp4` (Kraftwerksschiff Banda Aceh).

## Node-Aufbau (seriell, Timeline Rec.709 Gamma 2.4)
| Node | Inhalt | Datei / Wert |
|---|---|---|
| 1 CST | DJI Mavic Pro 1 D-Log → Rec.709 (Hersteller-LUT, 100 %) | `dji_mavicpro1_dlog_to_rec709.cube` = DJIs „Phantom 4 Dlog 3DLUT“ (2016-06-06), Quelle https://dl.djicdn.com/downloads/phantom_4/Phantom_4_Dlog_3DLUT_20160606.zip (sha256 7f6aa2ea85892267447dbd906b8b1cfa92a392079c7b5219f61f7ca90022a92b); für ffmpeg CRLF und Zeile `LUT_3D_INPUT_RANGE` entfernen |
| 2 Primär (je Einstellung) | Schatten anheben, Spitzlichter runden. Pilot: Kurve 0→0.03, 0.15→0.22, 0.40→0.48, 0.80→0.78, 1→0.97 | von Hand, je Shot |
| 3 Look | Sonne-Look: ca. 20 % heller, Schatten leicht petrol, Lichter warm, Grün +12° Richtung Petrol, Gelb leicht entsättigt | `assets/look_paprika_kino_sonne_v5.cube` (33³; Kette in `look_paprika_kino_sonne_v5.chain.txt`; mittlere Änderung 0,0557, max 0,200) |
| 4 Halation | Spitzlichter (über 72 %), Blur ~14 px, warm getönt, Screen 15 % | Resolve: Halation-OFX oder Parallel-Node |
| 5 Vignette | weich, Winkel PI/9 | Power Window, Gain −0,05 |
| 6 Korn | fein, temporal | Film Grain OFX, 35 mm fein, Deckkraft ~15 % |
| Zeichnung | Shot-Match der gezeichneten Clips auf das gegradete Realbild (Stärke 0,8) | je Übergang mit `scripts/match_lut.py` erzeugen |

## Nachweis (Pilot)
- LUT gegen Filterkette geprüft: mittlere Abweichung 1,3/255, max 6/255.
- Übergang v004: Mittelfarbe vor/nach Delta E 2,3; Helligkeit +24 bis +30 % gegenüber Petrol v3.
- Nikon-D7000-Material (kein Log): Node 1 weglassen, Node 3 gleiche LUT, Primär je Shot.
