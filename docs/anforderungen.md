# Anforderungen an die OL-Station

Stand: 27.11.2026. Diese Datei ist die Arbeitsfassung des Anforderungsdokuments aus der Planung.

## Ziel und Rahmen

Die Station ist der erste Baustein eines offenen, eigenständigen Postensystems für Orientierungslauf im Schulsport, nah an der Wettkampfpraxis.

- **Einsatz:** meist auf dem Schulgelände, zusammen mit Postenschirmen, die vor der Stunde ausgebracht werden.
- **Umfang:** 15 bis 20 Stationen, die ganze Klasse läuft einzeln.
- **Prinzip:** Der Läufer trägt einen passiven NFC-Chip, die Station schreibt Postennummer und Zeit darauf.
- **Nicht Teil dieses Projekts:** Handgerät, QR-Option fürs Handy, Live-Ergebnisse per Funk, Kompatibilität zu SportIdent oder Sportiduino.

## Grundsätze

Das System entsteht unabhängig von bestehenden Projekten und soll von möglichst vielen Schulen nachgebaut werden können.

- **Eigenständig:** eigenes Tag-Format, eigene Firmware, eigene Auswertung.
- **Offen:** Schaltung, Firmware, Druckdateien und Anleitung werden unter offener Lizenz veröffentlicht.
- **Nachbaubar:** Eine technikaffine Lehrkraft oder eine Schüler-AG baut eine Station mit wenig Löten.
- **Nur Standardteile:** keine eigens entworfene Platine, nur handelsübliche Module.
- **Ohne Netz:** Die Kernfunktion braucht weder WLAN noch Internet.

## Ablauf wie im Wettkampf

Der Ablauf folgt dem, was Läufer im Wettkampf erleben: Jede Station hat eine Rolle, gestempelt wird mit einem Chip am Finger.

1. **Löschen:** leert den Chip vor dem Lauf.
2. **Prüfen:** bestätigt, dass der Chip leer und lesbar ist.
3. **Start:** schreibt die Startzeit.
4. **Posten:** schreibt Postennummer und Zeit.
5. **Ziel:** schreibt die Zielzeit.
6. **Auslesen:** überträgt die Stempel in die Auswertung.

Anforderungen an den Stempelvorgang:

- Die Station meldet Erfolg mit Piep und Blinken erst, nachdem sie den geschriebenen Eintrag zurückgelesen hat.
- Zielwert für einen Stempel: unter 150 ms, im Prototyp zu messen.
- Ein zu früh weggezogener Chip erhält keine Rückmeldung, frühere Stempel bleiben lesbar.
- Jede Station protokolliert Chip-Nummer und Zeit zusätzlich im eigenen Speicher.

## Station

Eine Station besteht aus Standardmodulen auf einer lötbaren Platine im Breadboard-Raster und kostet höchstens 25 € Material.

| Baugruppe | Festlegung |
| --- | --- |
| Rechner | ESP32-C3-Board, gesteckt auf Buchsenleisten |
| Leser | RC522-Standardmodul, 13,56 MHz, direkt unter dem Stempelfeld |
| Uhr | DS3231-Echtzeituhr |
| Rückmeldung | Summer und helle LED |
| Strom | 4 × AA (NiMH oder Alkaline), Diode in Reihe, Ein-Aus-Schalter |
| Laufzeit | mindestens ein Schultag, Zielwert 20 Stunden |

Aufbau:

- Die Schaltung wird zuerst auf einem Steckbrett aufgebaut und mit dem Selbsttest geprüft.
- Danach wird sie eins zu eins auf die lötbare Platine mit gleichem Raster übertragen.
- Verdrahtet wird mit Drahtbrücken aus Schaltdraht von der Rolle, abgelängt und gebogen mit einer 3D-gedruckten Lehre. Für den Prototyp genügt ein handelsübliches Brückenset.
- Die Anleitung nennt für jedes Teil die Lochposition, zum Beispiel „Draht von a3 nach a12“.

Gehäuse:

- 3D-Druck aus PETG oder ASA, ohne Stützstruktur druckbar.
- Regenfest, mit markiertem Stempelfeld und gut sichtbarer Postennummer.
- Befestigung für Postenschirm, Erdspieß und Zaun.
- Öse zur Sicherung mit Kabelbinder oder Drahtseil im öffentlichen Raum. Sie führt durch Deckel und Boden, die Sicherung verschließt damit auch das Gehäuse.

## Läufer-Tag und Tag-Format

Läufer tragen einen NTAG215-Chip in Fingerform, das Tag-Format ist für alle Tag-Arten gleich aufgebaut.

- **Chip:** NTAG215 als Pflicht, Kosten unter 1 € je Stück.
- **Bauform:** gedruckter Fingerhalter mit eingelegtem Chip.
- **Kapazität:** 61 Stempel je Lauf.
- **Kopf:** Kennung, Formatversion, Tag-Typ (Läufer, Postenschild, Lehrer) und Tag-Nummer.
- **Stempel:** ein Eintrag aus Postennummer, Zeit und Prüfsumme (8 Byte), Einträge werden nur angehängt.
- **Spezifikation:** Der Entwurf des Byte-Layouts steht in `tag-format.md`.

## Firmware

Alle Stationen laufen mit derselben Firmware, die Rolle wird eingestellt und nicht programmiert.

- **Einrichtung:** Rolle und Postennummer per Lehrer-Tag oder Weboberfläche.
- **Zeitabgleich:** Eine Masterstation verteilt die Uhrzeit per Funk, bevor die Stationen ausgebracht werden.
- **Selbsttest:** Beim Einschalten prüft die Station Leser, Uhr, Speicher und Batterie und meldet das Ergebnis per Piep- und Blinkcode.
- **Installation:** per Browser über USB, ohne Entwicklungsumgebung.
- **Aufbau:** Leser-Ansteuerung, Stempellogik und Funk sind getrennte Module, damit das Handgerät sie später übernimmt.

## Auslesen und Auswertung

Eine Auslesestation zeigt die Ergebnisse in einer Weboberfläche im Browser, ohne Installation auf Schulrechnern.

- **Zugang:** Die Auslesestation spannt ein eigenes WLAN auf.
- **Anzeige:** Laufzeit, Zwischenzeiten, Reihenfolgeprüfung und Fehlstempel.
- **Export:** CSV und IOF-XML.
- **Datenmodell:** Listen aus Läufer, Postennummer und Zeit, unabhängig von der Quelle.
- **Datenschutz:** Chips tragen nur Nummern, die Zuordnung zu Namen bleibt lokal, keine Cloud und keine Konten.

## Vorsorge für Handgerät und QR

Drei Festlegungen gelten schon jetzt, mehr Vorsorge gibt es bewusst nicht.

1. Ein gemeinsames Tag-Format mit Typ-Feld. Die Station ignoriert Postenschild-Tags.
2. Eine Auswertung, der die Quelle der Stempel egal ist.
3. Feste Postennummern, die auf Postenschirm, Station und später auf Postenschild und QR-Code gleich sind.

## Offene Punkte und nächste Schritte

Siehe `offene-punkte.md` und `roadmap.md`.
