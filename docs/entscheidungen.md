# Entscheidungen

Jeder Eintrag nennt die Entscheidung, den Grund und die verworfenen Alternativen. Status „entschieden“ heißt: vom Projektverantwortlichen bestätigt. Status „Vorschlag“ heißt: aus der Planung, noch nicht bestätigt.

## E01 Station zuerst, Handgerät später

- **Status:** entschieden (27.11.2026)
- **Entscheidung:** Zuerst entsteht die reine RFID-Station. Das reine RFID-Handgerät ist ein späteres, getrenntes Projekt.
- **Grund:** Auf dem Schulgelände werden ohnehin Postenschirme ausgebracht. Der Hauptvorteil des Handgeräts, die entfallende Aufbauzeit, zählt dort nicht. Die Station ist die erprobte Bauform, einfacher zu bauen, und die ganze Klasse kann einzeln laufen, weil jeder Läufer nur einen Chip für Centbeträge braucht.
- **Verworfen:** Kombigerät, das beide Rollen übernimmt. Es wäre größer und schwerer als ein reines Handgerät, die Antenne wäre ein Kompromiss, und die Firmware bräuchte zwei Betriebsarten.

## E02 Eigenständiges Projekt

- **Status:** entschieden (27.11.2026)
- **Entscheidung:** Das Projekt entsteht völlig unabhängig von Sportiduino und SportIdent.
- **Grund:** Freie Hand bei Format, Bedienung und Lizenz. Ziel ist, möglichst vielen Schulen OL nah an der Wettkampfpraxis zu ermöglichen.
- **Preis:** Alles muss selbst getestet werden, vor allem der Stempelvorgang.
- **Folge:** Kein Code und kein Datenformat aus Sportiduino übernehmen. Sportiduino steht unter GPL-3.0.

## E03 NFC mit NTAG215

- **Status:** entschieden
- **Entscheidung:** 13,56 MHz, Chip NTAG215, Leser RC522.
- **Grund:** Chips kosten Centbeträge, das Gehäuse bleibt geschlossen, ein Lesevorgang dauert etwa ein Zehntel einer Sekunde und funktioniert bei Dunkelheit und Schmutz.
- **Verworfen:** QR-Scanner im Eigenbaugerät. Das Scanner-Modul ist deutlich teurer, braucht mehr Strom, liest langsamer und benötigt ein Sichtfenster.

## E04 ESP32-C3 als Rechner

- **Status:** entschieden
- **Entscheidung:** ESP32-C3-Board statt eines stromsparenden 8-Bit-Controllers.
- **Grund:** WLAN und ESP-NOW ermöglichen Zeitabgleich, Einrichtung, Weboberfläche und Installation per Browser. Der höhere Stromverbrauch ist unkritisch, weil eine Station eine Doppelstunde läuft und nicht wochenlang im Wald steht. Überschlag: rund 50 mA Dauerstrom.

## E05 Echtzeituhr DS3231

- **Status:** entschieden
- **Entscheidung:** Jede Station bekommt eine DS3231.
- **Grund:** Stationen brauchen eine gemeinsame Zeit. Die interne Uhr des ESP läuft im Schlafmodus ungenau.

## E06 Nachbau-Niveau

- **Status:** entschieden (27.11.2026)
- **Entscheidung:** Technikaffine Lehrkräfte oder Schüler kommen mit wenig Löten zum Ziel. Keine eigens entworfenen Platinen.
- **Verlauf:** Volle Laientauglichkeit war zeitweise Kriterium und wurde wieder gestrichen. Löten ist in Ordnung.
- **Verworfen:** Stecksystem ohne Löten (M5StickC Plus2 mit RFID-Unit, rund 35 € je Gerät, kleiner Akku). Eigene bestückte Platine.

## E07 Aufbau auf Breadboard-Rasterplatine

- **Status:** entschieden (27.11.2026), Details als Vorschlag
- **Entscheidung:** Lötbare Platine im Breadboard-Raster. Erst stecken, dann löten.
- **Grund:** Die Verbindungen sind dieselben wie beim Steckbrett, ein getesteter Aufbau lässt sich Loch für Loch übertragen. Reihen und Spalten sind beschriftet, die Anleitung kommt ohne Schaltplan aus.
- **Vorschläge zu Details:** ESP-Board und Uhr auf Buchsenleisten. Leser im Deckel unter dem Stempelfeld, über ein achtadriges Kabel verbunden, beidseitig gelötet. Batteriehalter mit Schalter und Litzen.
- **Aufwand:** geschätzt 60 bis 80 Lötstellen je Station.

## E08 Drahtbrücken von der Rolle, Lehre aus dem 3D-Drucker

- **Status:** entschieden (27.11.2026)
- **Entscheidung:** Für die Serie wird Schaltdraht von der Rolle verwendet und mit einer 3D-gedruckten Lehre abgelängt und gebogen. Für den Prototyp genügt ein fertiges Brückenset.
- **Grund:** Ein Set enthält von jeder Länge nur zehn Stück.
- **Auslegung der Lehre:** Ablängnut mit Anschlag, Marke für die Abisolierlänge, Biegekanten im 2,54-mm-Raster, nur die Längen des eigenen Layouts, beschriftet mit Länge und Drahtfarbe, parametrisch aus der Verdrahtungsliste erzeugt.
- **Vorschlag:** zusätzlich eine Bestückungsmaske, die auf der Platine liegt und nur die belegten Löcher freilässt.

## E09 Stromversorgung mit AA-Zellen

- **Status:** entschieden (27.11.2026), Diode als Vorschlag
- **Entscheidung:** 4 × AA, NiMH oder Alkaline, mit einer Siliziumdiode in Reihe am 5-V-Eingang des Boards.
- **Grund für AA:** keine Lithiumzellen im Gelände, kein Laden von 20 Geräten per USB, Zellen in Sekunden getauscht.
- **Grund für vier Zellen:** Drei NiMH-Zellen liegen nur knapp über 3,3 V. Vier Zellen geben dem Spannungsregler genug Reserve bis zum Entladeende.
- **Grund für die Diode:** Vier frische Alkaline-Zellen liefern über 6 V. Die Regler der in Frage kommenden Boards sind nur bis 6 V spezifiziert. Die Diode senkt die Spannung um etwa 0,6 bis 0,7 V und schützt zugleich vor verpolt eingelegten Zellen. Seeed schreibt für den 5-V-Eingang des XIAO ohnehin eine Diode vor.
- **Zu messen:** Spannung am Board mit frischen Alkaline-Zellen und mit fast leeren NiMH-Zellen.
- **Vergleich in M1 (27.11.2026):** Neben der 1N4001 wird eine Schottky-Diode (zum Beispiel 1N5817) bestellt und gemessen. Sie lässt mehr Reserve bei fast leeren Akkus, senkt frische Alkaline-Zellen aber weniger ab. Der Typ wird nach der Messung festgelegt.
- **Verworfen:** 3 × AA (zu wenig Reserve, kein Platz für einen Verpolschutz), Akku mit USB-Laden.

## E10 Auslesen und Export

- **Status:** entschieden
- **Entscheidung:** Auslesestation mit eigenem WLAN und Weboberfläche. Export als CSV und IOF-XML.
- **Grund:** keine Installation auf Schulrechnern. IOF-XML ist das Austauschformat der Wettkampfsoftware, Ergebnisse lassen sich in vorhandenen Werkzeugen weiterverwenden.

## E11 Vorsorge für das Handgerät

- **Status:** entschieden (27.11.2026)
- **Entscheidung:** Nur drei Festlegungen: gemeinsames Tag-Format mit Typ-Feld, quellenunabhängige Auswertung, feste Postennummern.
- **Grund:** Mehr Vorsorge würde die Station unnötig kompliziert machen.
- **Geändert (29.11.2026):** Die Vorsorge galt ursprünglich auch der QR-Option. Diese entfällt (E24), die drei Festlegungen bleiben.

## E12 Funk nur als Zusatz

- **Status:** entschieden
- **Entscheidung:** Funk dient dem Zeitabgleich im Nahbereich und der Einrichtung. Die Kernfunktion kommt ohne Funk aus.
- **Grund:** Im Wald ist mit etwa 50 bis 150 m Reichweite zu rechnen (Schätzung aus veröffentlichten Messungen). Ein Waldkurs ist größer. Live-Funktionen im Wald würden LoRa brauchen und lassen sich später nachrüsten, wenn die Firmware den Funkweg als optional behandelt.

## E13 Kostenziel

- **Status:** entschieden (28.11.2026)
- **Entscheidung:** höchstens 25 € Material je Station, ohne Batterien.
- **Stand 28.11.2026:** Mit Board und Bezugsquelle aus E18 und E19 liegt die Schätzung bei etwa 23 bis 24 €. Davon sind 5 bis 6 € für Gehäuse, Draht und Kleinteile noch nicht mit Händlerpreisen belegt.

## E14 Stempel mit 8 Byte und Prüfsumme, NTAG215 als Pflicht

- **Status:** entschieden (27.11.2026)
- **Entscheidung:** Ein Stempel belegt 8 Byte und trägt eine Prüfsumme. NTAG215 ist der einzige unterstützte Läufer-Chip.
- **Grund:** Wird ein Chip mitten im Schreiben weggezogen, kann Datenmüll entstehen. Ein Stempel mit 4 Byte hat keinen Platz für eine Prüfsumme. Mit 8 Byte werden beschädigte Einträge erkannt.
- **Folge:** 61 Stempel je Lauf auf NTAG215. NTAG213 fasst in diesem Format nur 16 Stempel und entfällt.
- **Nebeneffekt:** Jeder Stempel trägt die volle Uhrzeit, die Zeitbasis im Kopf entfällt. Ein Byte bleibt für eine feinere Zeitauflösung frei.
- **Verworfen:** Stempel mit 4 Byte ohne Prüfsumme (33 Stempel auf NTAG213).
- **Details:** `tag-format.md`, inzwischen Entwurf v0.3 (E23).

## E15 Projektname „Postenfuchs“

- **Status:** entschieden (27.11.2026)
- **Entscheidung:** Das Projekt heißt „Postenfuchs“. Der Arbeitstitel „OL-Station“ entfällt. Die Dokumente sprechen weiter von der „Station“ als Gerät am Posten.
- **Grund:** Deutscher Name wie Anleitung und Bedienoberfläche, passt auch für Handgerät und QR-Option.
- **Nicht gewählt:** „OpenIdent“ (bisheriger Ordnername), „OpenPunch“, „Posten31“.
- **Offen:** Eine einfache Websuche am 27.11.2026 fand kein gleichnamiges Projekt. Eine Markenrecherche steht noch aus, obwohl das Repository seit dem 28.11.2026 öffentlich ist (E21).

## E16 Lizenzen

- **Status:** entschieden (27.11.2026)
- **Entscheidung:** Copyleft für alle drei Teile: Firmware unter GPL-3.0, Hardware-Unterlagen unter CERN-OHL-S (Version 2), Anleitung und Dokumentation unter CC BY-SA 4.0.
- **Grund:** Ableitungen bleiben offen. Die Auswahl an Bibliotheken ist am größten, weil auch GPL- und LGPL-Code eingebunden werden darf.
- **Folge:** Fremde Bibliotheken müssen mit GPL-3.0 vereinbar sein. Die Lizenzprüfung je Bibliothek bleibt Pflicht. E02 gilt unverändert: kein Code und kein Format aus Sportiduino, auch wenn die Lizenz dieselbe ist.
- **Verworfen:** freizügige Lizenzen (MIT, CERN-OHL-P, CC BY 4.0), schwaches Copyleft (MPL-2.0, CERN-OHL-W).
- **Geklärt (28.11.2026):** Die Firmware steht unter GPL „Version 3 oder später“ (GPL-3.0-or-later). Die Lizenztexte liegen in `firmware/LICENSE`, `hardware/LICENSE` und `docs/LICENSE`, die Übersicht in `LICENSE.md`.

## E17 Sprache im Code

- **Status:** entschieden (27.11.2026)
- **Entscheidung:** Bezeichner englisch, Kommentare deutsch. Dokumentation und Bedienoberfläche bleiben deutsch.
- **Folge:** Die deutschen Modulnamen in `firmware-architektur.md` werden in M0 ins Englische übertragen.
- **Verworfen:** alles deutsch, alles englisch.

## E18 Board: Seeed XIAO ESP32-C3

- **Status:** entschieden (27.11.2026)
- **Entscheidung:** Als ESP32-C3-Board wird der Seeed XIAO ESP32-C3 verwendet.
- **Grund:** Markenboard mit Herstellerdokumentation, bei mehreren Händlern erhältlich. Seeed beschreibt die Speisung über den 5-V-Pin mit Diode, das passt zu E09.
- **Preis:** 6,60 € mit Stiftleiste bei Reichelt, 7,50 € ohne (Stand 27.11.2026, siehe `recherche.md`). Elektor verlangt 12,95 €.
- **Zu prüfen in M1:** Das Board hat laut Planung 11 nutzbare Pins bei einem Bedarf von 10 bis 11. Die Zuordnung muss ohne Reserve aufgehen und die Strapping-Pins berücksichtigen.
- **Verworfen:** SuperMini-Boards (günstiger, mehr Pins, schwankende Qualität), Vergleich beider Boards auf dem Steckbrett.

## E19 Bezugsquellen

- **Status:** entschieden (27.11.2026)
- **Entscheidung:** Die Bauteile kommen von deutschen Händlern. Eine Bestellung darf auf mehrere Shops verteilt werden.
- **Grund:** Schnelle Lieferung, Rechnung für die Schule, dauerhaft nachkaufbar. Für die Nachbaubarkeit zählt die Verfügbarkeit mehr als der niedrigste Preis.
- **Folge:** Mit dem Board von Reichelt und den übrigen Teilen von Berrybase liegt die Materialschätzung bei etwa 23 bis 24 € je Station (Preise vom 27.11.2026, siehe `hardware.md` und `recherche.md`). Allein von Reichelt wären es 29 bis 30 €, weil Leser und Uhr dort teurer sind. Das Kostenziel von 25 € ist damit erreichbar und seit dem 28.11.2026 bestätigt (E13).
- **Verworfen:** Direktimport, auch als Teil eines gemischten Bezugs.

## E20 Werkzeugkette: PlatformIO mit Arduino-Kern

- **Status:** entschieden (28.11.2026, mit der Freigabe des Plans für M0)
- **Entscheidung:** Gebaut, geladen und getestet wird mit PlatformIO Core. Die Firmware nutzt den Arduino-Kern für ESP32. Die Tests der Kernlogik laufen mit Unity auf dem PC.
- **Versionen:** PlatformIO Core 6.2.0, Plattform `espressif32` 8.0.0 (in `platformio.ini` festgeschrieben), Arduino-Kern 3.3.12, Unity 2.6.1.
- **Grund:** Ein Werkzeug für Bauen, Laden und Testen. Der XIAO ESP32-C3 wird als Board `seeed_xiao_esp32c3` unterstützt.
- **Lizenzprüfung:** Nach den Angaben in den Paketen vom 28.11.2026: PlatformIO Core und die Plattform Apache-2.0, Arduino-Kern LGPL-2.1 oder später, Unity MIT. Alle sind mit GPL-3.0 vereinbar. Unity wird nur in den Tests verwendet. Compiler und Ladewerkzeug stehen unter GPL, werden aber nicht Teil der Firmware.
- **Nicht gewählt:** ESP-IDF ohne Arduino-Kern, Arduino-IDE.

## E21 Öffentliches Repository auf GitHub

- **Status:** entschieden (28.11.2026)
- **Entscheidung:** Das Projekt liegt öffentlich unter <https://github.com/dennismarcbusch/Postenfuchs>.
- **Folge:** Alles im Repository ist öffentlich lesbar. Namen von Schülerinnen und Schülern, Läuferlisten und Ergebnisse gehören nicht hinein.

## E22 Löschen und Prüfen als eigene Rollen

- **Status:** entschieden (28.11.2026)
- **Entscheidung:** Löschen und Prüfen sind eigene Rollen wie im Wettkampf. Jede Station kann sie übernehmen, weil alle dieselbe Firmware haben (feste Entscheidung 7 in `CLAUDE.md`, Rollenliste in `anforderungen.md`).
- **Grund:** Der Ablauf bleibt nah an der Wettkampfpraxis.
- **Folge:** Die Startstation löscht und prüft nicht. Für einen Lauf wie im Wettkampf werden zwei Stationen zusätzlich gebraucht.
- **Verworfen:** Löschen und Prüfen als Aufgabe der Startstation.

## E23 Tag-Format: Kennung, Codes und Prüfsumme

- **Status:** entschieden (28.11.2026)
- **Entscheidung:**
  - Kennung: die Byte 0x50 und 0x46, als Text „PF“.
  - Codes: 2 für Prüfen, 3 für Start, 4 für Ziel. Löschen schreibt keinen Stempel.
  - Prüfsummenverfahren: CRC-16/CCITT-FALSE.
  - Die Seriennummer des Chips geht in die Prüfsummen von Kopf und Stempel ein.
- **Grund:** „PF“ ist im Speicherabbild sofort erkennbar und nicht mit einem leeren NDEF-Chip ab Werk zu verwechseln. Mit der Seriennummer in der Prüfsumme lassen sich Kopf und Stempel nicht einfach auf einen anderen Chip kopieren.
- **Folge:** Das Tag-Format steht jetzt als Entwurf v0.3 in `tag-format.md`, die Formatversion auf dem Chip ist 3. Ein Ersatzchip braucht einen neu geschriebenen Kopf. Die Auswertung braucht zum Prüfen die Seriennummer des Chips.
- **Verworfen:** Kennung „OL“, Seriennummer nur in der Prüfsumme der Stempel, Prüfsummen ohne Seriennummer.

## E24 QR-Option entfällt

- **Status:** entschieden (29.11.2026)
- **Entscheidung:** Die QR-Option fürs Handy entfällt für Postenfuchs. Sie wird auch nicht mehr als späteres Projekt geführt. Das Handgerät bleibt ein späteres, getrenntes Projekt (E01).
- **Grund:** nicht festgehalten. Die Planung nannte für den Schulbetrieb drei Nachteile: QR-Codes lassen sich fotografieren und weitergeben, private Handys hat nicht jeder dabei, und eine App wirft Fragen zum Datenschutz auf.
- **Folge:** Die Vorsorge aus E11 gilt nur noch dem Handgerät. Das Tag-Format ändert sich nicht. Aus `spaeter-handgeraet-und-qr.md` wird `spaeter-handgeraet.md`.

## E25 Name des Handgeräts: „Postenfuchs Pfote“

- **Status:** entschieden (29.11.2026)
- **Entscheidung:** Das spätere Handgerät heißt „Postenfuchs Pfote“, kurz „Pfote“. „Postenfuchs“ bleibt der Name des ganzen Systems (E15).
- **Grund:** Das Gerät wird ans Postenschild gehalten wie eine aufgelegte Pfote, und ein Pfotenabdruck ist ein Stempel. Der Name ist kurz, deutsch und passt zum Fuchs.
- **Folge:** „Handgerät“ bleibt in den Dokumenten die Bezeichnung der Bauform, so wie „Station“ für das Gerät am Posten.
- **Nicht gewählt:** „Spürnase“, „Handgerät“ ohne eigenen Namen.
- **Offen:** Ob es im OL-Umfeld schon ein Produkt dieses Namens gibt, ist nicht geprüft.

## E26 CAD-Werkzeug: build123d

- **Status:** entschieden (29.11.2026)
- **Entscheidung:** Druckteile werden mit build123d konstruiert, einer Python-Bibliothek auf dem CAD-Kern OpenCascade. Blender dient nur für die Bilder.
- **Grund:** Die Maße bleiben Parameter in einem Skript, das Ergebnis sind STEP und STL. Das Skript prüft die Teile gleich mit (Durchdringungen, Druckbett, Überhänge).
- **Folge:** Die Umgebung liegt in `hardware/.venv` und wird nicht eingecheckt, die Version steht in `hardware/requirements.txt` (build123d 0.13.0). Lizenzen: build123d Apache-2.0, OpenCascade LGPL-2.1. Beide sind nur Werkzeug, die erzeugten Dateien stehen unter CERN-OHL-S wie alle Hardware-Unterlagen (E16).
- **Verworfen:** nur Blender (liefert kein STEP, Passungen sind mühsam), OpenSCAD (kein STEP, war nicht installiert).

## E27 Befestigung: Gurtschlitze und Stabaufnahme

- **Status:** entschieden (29.11.2026)
- **Entscheidung:** Die Station bekommt Gurtschlitze für Kabelbinder oder Klettband und eine Aufnahme für einen Rundstab als Erdspieß, dazu eine Öse für den Postenschirm.
- **Grund:** Damit sind die drei Fälle aus den Anforderungen abgedeckt: Postenschirm, Erdspieß und Zaun.
- **Umsetzung im Entwurf v0.1:** vier Laschen mit Schlitz auf Bodenhöhe an den Längsseiten. Die Stabaufnahme ist ein eigenes Druckteil, das durch die Gurtschlitze unter den Boden geschraubt wird. Der Rundstab hat 20 mm, das Maß ist einstellbar. Einzelheiten in `hardware/gehaeuse/README.md`.
- **Noch zu bestätigen:** Das eigene Teil weicht von „direkt angeformt“ in `hardware.md` ab, siehe Punkt 21 in `offene-punkte.md`.
- **Verworfen:** nur Gurtschlitze, nur Stabaufnahme.
