# Start

So wird aus diesem Ordner ein Claude-Code-Projekt.

## Einrichten

1. Ordner nach `~/dev/ol-station` entpacken.
2. Git anlegen:

   ```bash
   cd ~/dev/ol-station
   git init
   git add .
   git commit -m "Projektgerüst aus der Planung"
   ```

3. Claude Code im Ordner starten: `claude`
4. Den ersten Prompt unten einfügen.

Falls der Projektordner per Nextcloud zwischen zwei Rechnern synchronisiert wird:

- Den Build-Ordner `.pio/` von der Synchronisation ausnehmen. Er ist groß und rechnerspezifisch.
- Nicht auf beiden Rechnern gleichzeitig im selben Repository arbeiten. Ein Git-Remote ist für den Abgleich robuster als die Dateisynchronisation von `.git/`.

## Vor der ersten Sitzung entscheiden

Projektname, Lizenzen und Board sind seit dem 27.11.2026 entschieden (E15, E16 und E18 in `docs/entscheidungen.md`). Seit dem 28.11.2026 sind Löschen und Prüfen eigene Rollen (E22), und Kennung, Codes und Prüfsumme des Tag-Formats stehen fest (E23). Vor M1 und M2 ist damit nichts mehr offen.

## Erster Prompt

```text
Lies CLAUDE.md und danach docs/anforderungen.md, docs/entscheidungen.md,
docs/hardware.md, docs/tag-format.md, docs/firmware-architektur.md,
docs/roadmap.md und docs/offene-punkte.md.

Fasse mir in höchstens zehn Punkten zusammen, was du verstanden hast, und
nenne Widersprüche oder Lücken, die dir in den Dokumenten auffallen.

Stelle mir dann die Fragen aus docs/offene-punkte.md, die du für die
Meilensteine M0 und M1 brauchst. Entscheide keinen offenen Punkt selbst.

Wenn die Fragen geklärt sind, schlage einen Plan für M0 vor und warte auf
meine Freigabe, bevor du Dateien anlegst.
```

## Folgeprompts

Für M1, sobald die Bauteile da sind:

```text
Wir beginnen M1 aus docs/roadmap.md. Prüfe zuerst das Pinout des gewählten
Boards gegen docs/hardware.md und korrigiere den Pin-Vorschlag. Erstelle
dann die Verdrahtungsliste für den Steckbrett-Aufbau als Tabelle mit
Lochpositionen und ein minimales Testprogramm, das die Chip-Nummer eines
aufgelegten NTAG-Chips ausgibt.
```

Für M2, unabhängig von der Hardware:

```text
Wir beginnen M2 aus docs/roadmap.md. Setze das Tag-Format aus
docs/tag-format.md als hardwareunabhängige Bibliothek um, mit Tests, die
auf dem PC laufen. Nenne mir vorher die offenen Fragen aus dem Abschnitt
„Offene Fragen zum Format“, die du dafür entschieden brauchst.
```

## Einkaufsliste für den Steckbrett-Prototyp

Für zwei Stationen und eine Auslesestation, aufgeteilt auf zwei Shops. Preise vom 27.11.2026 inklusive Mehrwertsteuer, Einzelheiten in `docs/recherche.md`.

**Reichelt** (Versand 5,95 €)

| Menge | Teil | Artikel | Einzelpreis |
| --- | --- | --- | --- |
| 3 | Seeed XIAO ESP32-C3 mit Stiftleiste | XIAO ESP32C3 H | 6,60 € |
| 5 | Diode 1N4001 | 1N 4001 | 0,03 € |
| 5 | Schottky-Diode 1N5817 zum Vergleich | 1N 5817 | 0,05 € |

**Berrybase** (Versand 4,95 €)

| Menge | Teil | Einzelpreis |
| --- | --- | --- |
| 3 | RFID Lesegerät mit SPI Schnittstelle (RC522, 40 × 60 mm) | 2,40 € |
| 3 | DS3231 Real Time Clock Modul für Raspberry Pi | 3,90 € |
| 3 | Breadboard mit 400 Kontakten | 1,60 € |
| 1 | Drahtbrückenset für Breadboards, 350 Stück | 9,90 € |
| 1 | Jumper-Kabel-Set (Dupont, 20 cm) | 4,90 € |
| 3 | KY-006, passives Buzzer-Modul | 1,10 € |
| 3 | Batteriehalter für 4 × AA mit Schalter und Anschlusskabel | 1,50 € |
| 1 | NTAG215, 25 mm, selbstklebend, 10 Stück | 4,40 € |
| 1 | NTAG215-Schlüsselanhänger, 10 Stück | 5,70 € |

Zusammen rund 88 € mit Versand. Dazu kommen einige LEDs mit Vorwiderständen, AA-Zellen (Alkaline und NiMH für die Messung in M1) und 3 USB-C-Datenkabel, falls nicht vorhanden.

- Auf die Typangabe der Chips achten, NTAG213 ist zu klein.
- Die Lieferbarkeit der Berrybase-Artikel ist außer beim Leser nicht geprüft. Das Uhrmodul DS3231 war dort am 29.11.2026 als nicht lieferbar gekennzeichnet. Reichelt führt ein kompatibles Modul für 4,60 €.
- Die lötbare Platine (Berrybase, „Permanent PCB Breadboard mit 400 Kontakten“, 2,20 €) wird erst für M7 gebraucht, kann aber gleich mitbestellt werden.
