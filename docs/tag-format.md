# Tag-Format (Entwurf v0.2)

Dieser Entwurf stammt aus der Planung und ist noch nicht am Chip erprobt. Speicherangaben und Befehle vor der Umsetzung gegen das NXP-Datenblatt der NTAG21x-Reihe prüfen.

Änderung gegenüber v0.1 (27.11.2026): Stempel mit 8 Byte und Prüfsumme, NTAG215 als Pflicht-Chip, absolute Zeit je Stempel statt einer Zeitbasis im Kopf.

## Ziele

- Ein Format für alle Tag-Arten: Läufer, Postenschild (später), Lehrer.
- Abgebrochene Schreibvorgänge werden erkannt.
- Stempel werden nur angehängt.
- Erweiterbar über eine Versionsnummer.

## Chip

NTAG215 ist Pflicht. Eine Seite hat 4 Byte, der Nutzspeicher beginnt bei Seite 4.

| Chip | Nutzseiten | Stempel in diesem Format | Einordnung |
| --- | --- | --- | --- |
| NTAG213 | 4 bis 39 | 16 | zu wenig, nicht unterstützt |
| NTAG215 | 4 bis 129 | 61 | Pflicht |
| NTAG216 | 4 bis 225 | 109 | funktioniert, ist aber nicht nötig |

Der Schreibbefehl schreibt genau eine Seite. Der Befehl FAST_READ liest einen Seitenbereich in einem Zug.

## Kopf (Seiten 4 bis 7)

| Seite | Byte 0 | Byte 1 | Byte 2 | Byte 3 |
| --- | --- | --- | --- | --- |
| 4 | Kennung 1 | Kennung 2 | Formatversion | Tag-Typ |
| 5 | Tag-Nummer, hohes Byte | Tag-Nummer, niedriges Byte | reserviert | reserviert |
| 6 | Kopf-Prüfsumme, hohes Byte | Kopf-Prüfsumme, niedriges Byte | reserviert | reserviert |
| 7 | reserviert | reserviert | reserviert | reserviert |

- **Kennung:** zwei feste Byte, an denen die Station ein Tag dieses Systems erkennt. Werte noch festzulegen.
- **Formatversion:** 2 für diesen Entwurf.
- **Tag-Typ:** 1 Läufer, 2 Postenschild, 3 Lehrer.
- **Tag-Nummer:** die Nummer, die auf dem Chip aufgedruckt ist.
- **Kopf-Prüfsumme:** CRC-16 über die Seiten 4 und 5.

## Stempel (ab Seite 8)

Ein Stempel belegt zwei aufeinanderfolgende Seiten, also 8 Byte.

| Seite | Byte 0 | Byte 1 | Byte 2 | Byte 3 |
| --- | --- | --- | --- | --- |
| erste | Code | Zeit, Byte 3 (höchstwertig) | Zeit, Byte 2 | Zeit, Byte 1 |
| zweite | Zeit, Byte 0 | reserviert | Prüfsumme, hohes Byte | Prüfsumme, niedriges Byte |

- **Zeit:** Sekunden seit 1.1.1970 UTC, 4 Byte.
- **Reserviertes Byte:** für eine spätere feinere Zeitauflösung, vorerst 0.
- **Prüfsumme:** CRC-16 über die ersten 6 Byte des Stempels. Vorschlag für das Verfahren: CRC-16/CCITT-FALSE.
- **Leerer Platz:** Die erste Seite besteht aus vier Nullbytes. Der Code 0 ist deshalb ungültig.
- **Kapazität:** 61 Stempel auf NTAG215.

## Schreibreihenfolge

Die Station schreibt zuerst die zweite Seite, dann die erste.

- Bricht der Vorgang nach der zweiten Seite ab, bleibt der Platz leer. Der nächste Stempel überschreibt ihn sauber.
- Bricht er während der ersten Seite ab, steht dort Datenmüll. Die Prüfsumme erkennt den Eintrag als beschädigt.

## Codes

Angelehnt an die Wettkampfpraxis, in der Postennummern bei 31 beginnen.

| Code | Bedeutung |
| --- | --- |
| 0 | leer |
| 2 | Prüfen (Vorschlag) |
| 3 | Start (Vorschlag) |
| 4 | Ziel (Vorschlag) |
| übrige Werte von 1 bis 30 | reserviert für Sonderstationen |
| 31 bis 254 | Posten |
| 255 | reserviert |

## Abläufe

**Stempeln**

1. Chip erkennen, Kopf lesen, Kennung, Version, Typ und Kopf-Prüfsumme prüfen.
2. Ersten leeren Platz suchen.
3. Zweite Seite schreiben, dann erste Seite.
4. Beide Seiten zurücklesen und vergleichen.
5. Erst dann Piep und Blinken. Zusätzlich Chip-Nummer und Zeit im Stationsspeicher protokollieren.

**Löschen**

1. Kopf prüfen oder neu schreiben.
2. Bei allen belegten Plätzen die erste Seite mit Nullen überschreiben.

**Prüfen**

Kopf lesen, alle Plätze müssen leer sein.

## Beschädigte Einträge in der Auswertung

- Ein Eintrag mit falscher Prüfsumme wird als ungültig markiert und angezeigt, nicht stillschweigend verworfen.
- Danach wird normal weitergelesen.
- Das Sicherungsprotokoll der betroffenen Station klärt, ob der Läufer dort war.

## Fehlerfälle

- Chip voll: deutliches Fehlersignal, kein Schreiben.
- Fremder Chip, falscher Chip-Typ (zum Beispiel NTAG213) oder unbekannte Version: Fehlersignal, kein Schreiben.
- Falscher Tag-Typ: ignorieren.
- Chip zu früh weggezogen: keine Rückmeldung, siehe Schreibreihenfolge.
- Derselbe Chip zweimal kurz hintereinander an derselben Station: kein zweiter Eintrag, aber erneute Rückmeldung.

## Lehrer-Tags (Skizze)

Typ 3. Die erste Datenseite enthält einen Befehl, zum Beispiel:

- Rolle setzen (Löschen, Prüfen, Start, Posten, Ziel, Auslesen)
- Postennummer setzen
- Zeitabgleich anfordern
- Sicherungsprotokoll ausgeben

Das Layout wird festgelegt, wenn die Einrichtung per Weboberfläche steht.

## Offene Fragen zum Format

1. **Prüfsummenverfahren:** CRC-16/CCITT-FALSE bestätigen. Soll die Seriennummer des Chips in die Prüfsumme eingehen? Das würde Stempel an den Chip binden und das Kopieren zwischen Chips erschweren.
2. **Stempelzeit:** Ein Stempel braucht jetzt zwei Schreibvorgänge und das Rücklesen. Ob das Ziel von 150 ms hält, zeigt die Messung.
3. **Suche nach dem ersten leeren Platz:** lineares Lesen in Blöcken oder binäre Suche. Entscheidend ist die gemessene Stempelzeit.
4. **Schreibschutz:** Läufer-Chips lassen sich mit einem Handy überschreiben. Das Sicherungsprotokoll der Stationen deckt Manipulation auf. Ein Passwortschutz der Chips wäre eine spätere Ergänzung.
5. **Chips ab Werk:** Neue Chips sind oft mit einer leeren NDEF-Nachricht vorformatiert. Die Lösch-Station muss damit umgehen.
6. **Feinere Zeitauflösung:** Das reservierte Byte ist dafür vorgesehen. Sekunden genügen für den Unterricht.
