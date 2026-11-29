# Firmware-Architektur (Vorschlag)

Dieser Vorschlag stammt aus der Planung. Die Werkzeugkette steht seit M0 fest (E20). Die Bibliotheken für Leser und Uhr sind Kandidaten und noch nicht geprüft.

## Grundsätze

- Eine Firmware für alle Rollen.
- Kernlogik ohne Hardwarebezug, auf dem PC testbar.
- Der Funkweg ist optional. Fällt er aus, funktioniert das Stempeln weiter.
- Module so schneiden, dass das spätere Handgerät Leser-Ansteuerung, Tag-Format und Auswertung übernimmt.

## Module

| Modul | Aufgabe | Hardwarebezug |
| --- | --- | --- |
| `tagformat` | Kopf und Stempel kodieren und dekodieren, ersten leeren Platz bestimmen, Schreibvorgänge für einen Stempel planen | keiner |
| `evaluation` | Auswertung: Laufzeit, Zwischenzeiten, Reihenfolgeprüfung, Fehlstempel, Export CSV und IOF-XML | keiner |
| `nfc` | RC522 ansteuern, Seiten lesen und schreiben, Chip-Typ erkennen | RC522 |
| `clock` | Uhr: DS3231 lesen und stellen, Zeitabgleich | DS3231 |
| `feedback` | Rückmeldung: Piep- und Blinkmuster für Erfolg, Fehler, Selbsttest | Summer, LED |
| `backuplog` | Sicherungsprotokoll im Flash (Chip-Nummer, Zeit) | Flash |
| `settings` | Einstellungen: Rolle, Postennummer, Stationsname dauerhaft speichern | Flash |
| `station` | Zustandsautomat je Rolle | alle |
| `radio` | Funk: Zeitabgleich per ESP-NOW, Übertragung beim Auslesen | WLAN-Funk |
| `web` | Eigenes WLAN und Weboberfläche der Auslesestation | WLAN |
| `selftest` | Selbsttest: Prüfung von Leser, Uhr, Speicher und Batterie beim Einschalten | alle |

Die Modulnamen sind englisch wie alle Bezeichner im Code (E17). Umgesetzt sind bisher `version` (Name und Version der Firmware) und `tagformat` (seit M2, mit Tests auf dem PC).

## Ablauf in der Rolle „Posten“

1. Warten auf einen Chip, Leser in kurzen Abständen abfragen.
2. Chip erkannt: Kopf lesen und prüfen.
3. Stempel schreiben und zurücklesen.
4. Rückmeldung geben, Eintrag ins Sicherungsprotokoll.
5. Warten, bis der Chip entfernt ist.

Die Rollen Start und Ziel laufen gleich ab, mit festem Code. Löschen und Prüfen stehen in `tag-format.md`.

## Auslesestation

- spannt ein eigenes WLAN auf
- liest aufgelegte Chips und nimmt die Stempel in die Ergebnisliste auf
- Weboberfläche: Läuferliste (Nummer und Name), Bahnen mit Soll-Reihenfolge, Ergebnisse, Export
- Namen und Bahnen werden in der Weboberfläche eingegeben oder als CSV geladen und bleiben auf dem Gerät

## Werkzeuge

Entschieden in E20:

- **Bauen und Flashen:** PlatformIO mit dem Arduino-Kern für ESP32-C3. Die Befehle stehen in `CLAUDE.md` und `firmware/README.md`.
- **Tests:** Unit-Tests mit Unity für `tagformat` und `evaluation` auf dem PC.

Noch Kandidaten:

- **RC522:** eine der verbreiteten MFRC522-Bibliotheken. Wartungsstand, Unterstützung für NTAG-Befehle und Lizenz prüfen. Falls nötig, die wenigen NTAG-Befehle selbst umsetzen.
- **Installation für Nachbauer:** Webseite mit Flash-Knopf über Web Serial (läuft in Chrome und Edge).
- **Export:** IOF-XML in Version 3.0, Ergebnisliste mit Zwischenzeiten.

## Zu messen im Prototyp

- Dauer eines Stempels von der Erkennung bis zum Piep (Ziel: unter 150 ms)
- Leseabstand durch den Gehäusedeckel
- Stromaufnahme im Warten und beim Stempeln, daraus die Laufzeit
- Gangabweichung der Uhren über einen Schultag
- Verhalten bei zu früh entferntem Chip

## Stromsparen

Nicht vorrangig. Erst messen, dann entscheiden. Naheliegende Schritte wären ein niedrigerer Prozessortakt, abgeschalteter Funk im Stationsbetrieb und Schlafphasen zwischen den Abfragen des Lesers.
