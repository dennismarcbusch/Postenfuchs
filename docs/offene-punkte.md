# Offene Punkte

Jeder Punkt nennt, ab welchem Meilenstein er entschieden sein muss, und die Empfehlung aus der Planung. Entscheidungen wandern nach `entscheidungen.md`.

Bereits entschieden und hier gestrichen: Stempelgröße und Chip-Typ (E14), Stromversorgung mit 4 × AA (E09), Projektname (E15), Lizenzen (E16), Sprache im Code (E17), ESP32-C3-Board (E18), Bezugsquellen (E19), Kostenziel (E13), Löschen und Prüfen (E22), Kennung, Codes und Prüfsumme (E23). Bei Punkt 13 ist die Befestigung entschieden (E27). Die Nummern der übrigen Punkte bleiben unverändert.

## Vor M0

Keine offenen Punkte mehr.

## Vor M1

6. **Diode.** Typ und Spannungsabfall am echten Aufbau bestätigen, siehe `hardware.md`. Für den Vergleich werden eine 1N4001 und eine Schottky-Diode (zum Beispiel 1N5817) bestellt.

## Vor M2

Keine offenen Punkte mehr. Die übrigen Fragen zum Format stehen in `tag-format.md` und hängen an Messungen am Chip.

## Vor M4

9. **Einrichtung.** Lehrer-Tags, Weboberfläche oder beides. Empfehlung: Weboberfläche zuerst, Lehrer-Tags als Komfort danach.
10. **Rückmeldung.** Eine LED oder zweifarbig. Lautstärke des Summers im Freien. Der Gehäuse-Entwurf v0.1 hat ein Leuchtfenster für eine LED und keine Schallöffnung.
18. **Einrichten neuer Chips.** Wer schreibt den Kopf auf einen neuen Chip, und woher kommt die Tag-Nummer? `tag-format.md` nennt beim Löschen nur „Kopf prüfen oder neu schreiben“. Aufgefallen bei M2 (29.11.2026), noch ohne Empfehlung.
19. **Chip-Nummer im Sicherungsprotokoll.** Die Station protokolliert laut Anforderungen „Chip-Nummer und Zeit“. Gemeint sein kann die Tag-Nummer aus dem Kopf, die Seriennummer des Chips oder beides. Aufgefallen bei M2 (29.11.2026), noch ohne Empfehlung.

## Vor M7

11. **Verbindung zwischen Platine und Leser.** Gelötetes Kabel oder gesicherte Steckverbindung.
12. **Bauform des Fingerchips.** Gedruckter Halter mit eingelegtem Chip, Befestigung am Finger.
13. **Gehäuseform.** Die Befestigung ist entschieden (E27). Die Form liegt als Entwurf v0.1 in `hardware/gehaeuse/` vor und bleibt offen, bis ein Probedruck mit den echten Bauteilen passt.
20. **Ein-Aus-Schalter.** Der Schalter des Batteriehalters liegt im Gehäuse, zum Schalten muss der Deckel mit vier Schrauben ab. Möglich wären: so lassen, ein Schalter in der Wand mit Dichtkappe, ein Magnetschalter ohne Öffnung. Aufgefallen beim Gehäuse-Entwurf (29.11.2026), noch ohne Empfehlung.
21. **Stabaufnahme als eigenes Teil.** Im Entwurf v0.1 ist sie ein angeschraubtes Druckteil, weil eine angeformte Aufnahme unter dem Boden nicht ohne Stützen druckbar wäre. `hardware.md` verlangt bisher „direkt angeformt“. Empfehlung: das eigene Teil bestätigen.

## Später

15. **Schreibschutz der Chips.**
16. **Feinere Zeitauflösung.** Ein Byte je Stempel ist dafür reserviert.
17. **Projekt-Webseite.** Das öffentliche Repository gibt es seit dem 28.11.2026 (E21).
