# Hardware

Alle Preise sind Schätzungen aus der Planung (November 2026). Wo ein Händlerpreis genannt ist, stammt er von Reichelt oder Berrybase, abgerufen am 27.11.2026, ohne Versand (siehe `recherche.md`). Alle Angaben zu Pins sind ungeprüfte Vorschläge.

## Bauteile je Station

| Teil | Schätzpreis | Anmerkung |
| --- | --- | --- |
| Seeed XIAO ESP32-C3 | ca. 7 € | 6,60 € mit Stiftleiste bei Reichelt, 8,50 € bei Berrybase. Entschieden in E18 |
| RC522-Modul, Standardgröße | ca. 2,50 € | 2,40 € bei Berrybase (40 × 60 mm, 3,3 V), 6,55 € bei Reichelt |
| DS3231-Uhrmodul | ca. 4 € | 3,90 € bei Berrybase (Raspberry-Pi-Bauform), 4,60 € bei Reichelt („kompatibler DS3231“) |
| Lötbare Platine im Breadboard-Raster, 400 Kontakte | ca. 2 € | 2,20 € bei Berrybase, 3,10 € bei Reichelt (Soldered, 84 × 54 mm, durchkontaktiert). Beschriftung der Reihen noch prüfen |
| Buchsenleisten | 1 € | für ESP-Board und Uhr, 1 × 40-polig 0,35 € bei Berrybase |
| Summer, LED, Vorwiderstand | ca. 1,50 € | passives Summermodul KY-006 1,10 € bei Berrybase |
| Batteriehalter 4 × AA mit Schalter, Diode | ca. 1,50 € | Halter mit Schalter und Anschlusskabel 1,50 € bei Berrybase, Dioden 0,03 bis 0,05 € bei Reichelt. Diodentyp nach der Messung in M1 |
| Schaltdraht, Kabel zum Leser | 1 € | Massivdraht, isoliert. Bei Berrybase 0,5 mm, 10 m für 1,90 € |
| Gehäuse (PETG oder ASA, etwa 100 g), Schrauben, Dichtung | 3–4 € | Der Entwurf v0.1 braucht massiv gerechnet bis zu 177 g, mit Stabhalter 213 g. Die Schätzung ist damit eher zu niedrig |
| **Summe** | **ca. 23–24 €** | Board von Reichelt, Rest von Berrybase, ohne Versand und Batterien. Allein von Reichelt wären es 29–30 €. Ziel: höchstens 25 € (E13) |

Dazu je Läufer ein NTAG215-Chip für unter 1 €.

## Auswahl des ESP32-C3-Boards

Entschieden (E18): Seeed XIAO ESP32-C3 (21 × 17,8 mm, Ladechip an Bord, 11 nutzbare Pins), bezogen von deutschen Händlern (E19). Kriterien der Auswahl:

- Stiftleisten im 2,54-mm-Raster, passend für Steckbrett und Rasterplatine
- USB-C
- dauerhaft und bei mehreren Händlern erhältlich
- brauchbare Antenne
- genug freie Pins (siehe unten)

Verworfen: die verbreiteten „SuperMini“-Boards (günstiger, mehr Pins, schwankende Qualität je nach Hersteller).

Antenne: Laut Händlerseite liegt dem XIAO eine externe Antenne für den U.FL-Anschluss bei. Sie braucht einen Platz im Gehäuse.

## Pinbedarf und Vorschlag

Bedarf: 10 bis 11 Pins. Der XIAO hat laut Planung 11 nutzbare Pins, die Zuordnung muss also ohne Reserve aufgehen.

| Funktion | Schnittstelle | Pins |
| --- | --- | --- |
| RC522 | SPI | SCK, MISO, MOSI, SS, RST (IRQ bleibt frei) |
| DS3231 | I2C | SDA, SCL |
| Summer | PWM | 1 |
| LED | Ausgang | 1 (2 bei zweifarbiger Rückmeldung) |
| Batteriespannung | ADC über Spannungsteiler | 1 |

Hinweise für die Zuordnung:

- Beim ESP32-C3 sind GPIO2, GPIO8 und GPIO9 Strapping-Pins. Sie dürfen beim Einschalten nicht von außen auf einen falschen Pegel gezogen werden.
- GPIO18 und GPIO19 gehören zum USB-Anschluss.
- Die Standard-Pins für SPI und I2C unterscheiden sich je nach Board. Die Zuordnung wird in M1 gegen das Pinout des gewählten Boards festgelegt.
- Der RC522 verträgt nur 3,3 V an Versorgung und Signalen.

## Stromversorgung

Entschieden: 4 × AA über eine Siliziumdiode am 5-V-Eingang des Boards. Der Spannungsregler des Boards erzeugt 3,3 V.

Überschlag der Spannungen (zu messen in M1):

| Zellen | Batteriespannung | am Board nach der Diode |
| --- | --- | --- |
| 4 × Alkaline, frisch | bis etwa 6,4 V | etwa 5,7 V |
| 4 × NiMH, voll | etwa 5,6 V | etwa 4,9 V |
| 4 × NiMH, im Betrieb | etwa 4,8 V | etwa 4,1 V |
| 4 × NiMH, fast leer | etwa 4,0 V | etwa 3,3 V |

- **Warum die Diode:** Die Regler der in Frage kommenden Boards sind nur bis 6 V spezifiziert, vier frische Alkaline-Zellen liegen darüber. Die Diode senkt die Spannung und schützt zugleich vor verpolt eingelegten Zellen.
- **Diodentyp:** In M1 werden die 1N4001 und eine Schottky-Diode (zum Beispiel 1N5817) verglichen. Die Tabelle oben rechnet mit rund 0,7 V Abfall.
- **Einbau:** Anode an den Pluspol des Batteriehalters, Kathode an den 5-V-Eingang.
- **Nicht gleichzeitig:** Batterien und USB sollten nicht gemeinsam speisen, solange das Verhalten des gewählten Boards nicht geklärt ist. Beim Flashen den Schalter ausschalten.
- **Auslesestation:** Der WLAN-Betrieb braucht kurzzeitig deutlich mehr Strom. Sie kann per USB versorgt werden.
- **Laufzeit:** Überschlag 50 mA Dauerstrom. Zielwert 20 Stunden.

## Aufbau

1. Steckbrett-Aufbau mit Selbsttest.
2. Übertragung auf die lötbare Platine mit gleichem Raster.
3. ESP-Board und Uhr auf Buchsenleisten.
4. Leser im Deckel direkt unter dem Stempelfeld, achtadriges Kabel, beidseitig gelötet.
5. Batteriehalter mit Schalter und Litzen.

Die Verdrahtungsliste ist die einzige Quelle für Anleitung, Ablänglehre und Bestückungsmaske. Vorschlag für das Format: eine Tabelle mit Bauteil oder Draht, Startloch, Zielloch, Länge und Farbe.

Geschätzter Lötaufwand: 60 bis 80 Lötstellen je Station, für Anfänger knapp eine Stunde.

## Gehäuse

Seit dem 29.11.2026 gibt es einen ersten druckbaren Entwurf (v0.1) in `hardware/gehaeuse/`, konstruiert mit build123d (E26). Er ist am Rechner geprüft und noch nicht gedruckt. Die Bauteilmaße darin sind Annahmen. Bilder: `bilder/gehaeuse-entwurf*.png`.

Anforderungen:

- PETG oder ASA, kein PLA (Sonne, Hitze)
- ohne Stützstruktur druckbar, großzügige Toleranzen, vier Schrauben
- regenfest, Deckel mit Dichtung
- markiertes Stempelfeld über der Antenne, Antenne mit Abstand zu Batterien und Metall
- Postennummer gut sichtbar
- Befestigung für Postenschirm, Erdspieß und Zaun, direkt angeformt. Entschieden sind Gurtschlitze und eine Stabaufnahme (E27). Im Entwurf v0.1 ist die Stabaufnahme ein angeschraubtes Teil, siehe Punkt 21 in `offene-punkte.md`
- Öse zur Sicherung im öffentlichen Raum (Anforderung vom 27.11.2026):
  - Öffnung groß genug für einen breiten Kabelbinder und ein dünnes Drahtseil
  - führt durch Deckel und Boden, die Sicherung verschließt damit auch das Gehäuse
  - kräftige Wandstärke, so gedruckt, dass die Zugkraft nicht quer zu den Schichten wirkt
  - schützt vor dem Mitnehmen im Vorbeigehen, nicht vor Werkzeug
- Summer und LED möglichst ohne Gehäuseöffnung (dünne Wand, durchscheinendes Material)

## Druckhilfen

- **Ablänglehre:** siehe E08 in `entscheidungen.md`.
- **Bestückungsmaske:** dünne Platte auf der Platine, die nur belegte Löcher freilässt.
- **Fingerhalter für den Chip:** Bauform noch offen.

## Werkzeug für Nachbauer

Lötkolben, Seitenschneider, Abisolierzange für 0,6-mm-Draht, 3D-Drucker oder Druckdienst, Rechner mit Chrome oder Edge für die Installation der Firmware.

## Läufer-Chips

- NTAG215 (504 Byte Nutzspeicher) ist Pflicht. NTAG213 ist zu klein für das Tag-Format.
- Beim Kauf auf die Typangabe achten. Viele günstige Angebote sind NTAG213.
- Bauformen im Handel: Aufkleber, Münzen, Schlüsselanhänger, Armbänder
- Auf Metall funktionieren normale Chips nicht. Das betrifft später die Postenschilder, nicht die Läufer-Chips.
