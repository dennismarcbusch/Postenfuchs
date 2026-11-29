# Fahrplan

Jeder Meilenstein hat ein Abnahmekriterium. Die Reihenfolge von M1 und M2 ist frei, M2 braucht keine Hardware.

## M0 Projekt einrichten

- Offene Punkte klären, die M0 und M1 betreffen (Name, Lizenz, Board).
- Werkzeugkette festlegen, leeres Firmware-Projekt anlegen, das baut.
- Befehle in `CLAUDE.md` eintragen.

**Abnahme:** Ein leeres Programm lässt sich bauen und auf das Board laden.

**Stand 28.11.2026:** Das leere Programm baut für den XIAO ESP32-C3, der Platzhalter-Test läuft auf dem PC. Das Laden auf das Board steht aus, bis ein XIAO da ist.

## M1 Steckbrett-Prototyp

- Pinzuordnung gegen das Pinout des Boards festlegen.
- Verdrahtungsliste mit Lochpositionen erstellen.
- Eine Station auf dem Steckbrett aufbauen.
- Testprogramm: Chip-Nummer lesen, Uhr lesen, Summer und LED ansteuern.
- Versorgung aus 4 × AA über die Diode messen, mit frischen Alkaline-Zellen und mit fast leeren NiMH-Zellen.

**Abnahme:** Ein aufgelegter NTAG-Chip wird erkannt, die Station piept und gibt Chip-Nummer und Uhrzeit aus.

## M2 Tag-Format als Bibliothek

- Offene Fragen aus `tag-format.md` entscheiden.
- `tagformat` umsetzen, mit Tests auf dem PC.

**Abnahme:** Die Tests decken Kopf, Stempel, vollen Chip, fremden Chip und beschädigte Einträge ab.

**Stand 29.11.2026:** Die Bibliothek `tagformat` ist umgesetzt. 47 Tests laufen auf dem PC und decken Kopf, Stempel, vollen Chip, fremden Chip und beschädigte Einträge ab. Die Firmware für den XIAO baut mit der Bibliothek. Am echten Chip wird das Format erst in M3 erprobt.

## M3 Stempelvorgang

- Stempel schreiben und zurücklesen.
- Stempelzeit und Leseabstand messen.
- Verhalten bei zu früh entferntem Chip testen.

**Abnahme:** 100 Stempel in Folge ohne Fehler, Messwerte stehen in `messungen.md`.

## M4 Rollen und Einrichtung

- Rollen Löschen, Prüfen, Start, Posten, Ziel.
- Einrichtung per Lehrer-Tag oder Weboberfläche.
- Selbsttest mit Piep- und Blinkcodes.
- Sicherungsprotokoll.

**Abnahme:** Ein vollständiger Lauf über zwei Stationen landet korrekt auf dem Chip.

## M5 Auslesen und Auswertung

- Auslesestation mit eigenem WLAN und Weboberfläche.
- Laufzeit, Zwischenzeiten, Reihenfolgeprüfung, Fehlstempel.
- Export als CSV und IOF-XML.

**Abnahme:** Ein Lauf wird ausgelesen, angezeigt und exportiert, ohne Software auf dem Rechner zu installieren.

## M6 Zeitabgleich

- Eine Masterstation verteilt die Uhrzeit per Funk.
- Gangabweichung über einen Schultag messen.

**Abnahme:** Alle Stationen weichen nach dem Abgleich um weniger als eine Sekunde voneinander ab.

## M7 Lötfassung und Gehäuse

- Übertragung auf die lötbare Platine.
- Ablänglehre und Bestückungsmaske aus der Verdrahtungsliste.
- Gehäuse mit Befestigung, Regen- und Falltest.
- Laufzeit mit einem Batteriesatz messen.

**Abnahme:** Eine gelötete Station im Gehäuse übersteht einen Schultag im Freien.

**Stand 29.11.2026:** Ein erster Entwurf des Gehäuses (v0.1) ist vorgezogen und liegt in `hardware/gehaeuse/`. Er ist am Rechner geprüft, aber nicht gedruckt, und rechnet mit angenommenen Bauteilmaßen. Lötfassung, Lehre, Maske und alle Tests stehen aus.

## M8 Test mit einer Klasse

- Kleinserie von etwa fünf Stationen.
- Eine Unterrichtsstunde mit Postenschirmen auf dem Schulgelände.

**Abnahme:** Alle Läufer haben ein vollständiges Ergebnis. Auffälligkeiten sind notiert.

## M9 Nachbau-Paket

- Bauanleitung mit Lochpositionen, Stückliste mit Bezugsquellen.
- Webseite zur Installation der Firmware.
- Nachbau-Test: Jemand ohne Projektkenntnis baut eine Station nach Anleitung.

**Abnahme:** Der Nachbau-Test gelingt ohne Rückfragen an das Projekt.

## Danach

- Serie von 15 bis 20 Stationen
- Handgerät als eigenes Projekt, siehe `spaeter-handgeraet.md`
