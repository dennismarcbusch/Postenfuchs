# Offene Punkte

Jeder Punkt nennt, ab welchem Meilenstein er entschieden sein muss, und die Empfehlung aus der Planung. Entscheidungen wandern nach `entscheidungen.md`.

Bereits entschieden und hier gestrichen: Stempelgröße und Chip-Typ (E14), Stromversorgung mit 4 × AA (E09), Projektname (E15), Lizenzen (E16), Sprache im Code (E17), ESP32-C3-Board (E18), Bezugsquellen (E19). Die Nummern der übrigen Punkte bleiben unverändert.

## Vor M0

Keine offenen Punkte mehr. Beim Anlegen der Lizenzdateien ist noch zu klären, ob die Firmware unter GPL „nur Version 3“ oder „Version 3 oder später“ steht (siehe E16).

## Vor M1

6. **Diode.** Typ und Spannungsabfall am echten Aufbau bestätigen, siehe `hardware.md`. Für den Vergleich werden eine 1N4001 und eine Schottky-Diode (zum Beispiel 1N5817) bestellt.

## Vor M2

7. **Löschen und Prüfen.** Eigene Stationen wie im Wettkampf oder Aufgabe der Startstation. Im Anforderungsdokument als Frage hinterlegt.
8. **Kennung, Codes und Prüfsumme.** Werte für die zwei Kennungsbyte und die Sondercodes festlegen, Prüfsummenverfahren bestätigen. Soll die Seriennummer des Chips in die Prüfsumme eingehen?

## Vor M4

9. **Einrichtung.** Lehrer-Tags, Weboberfläche oder beides. Empfehlung: Weboberfläche zuerst, Lehrer-Tags als Komfort danach.
10. **Rückmeldung.** Eine LED oder zweifarbig. Lautstärke des Summers im Freien.

## Vor M7

11. **Verbindung zwischen Platine und Leser.** Gelötetes Kabel oder gesicherte Steckverbindung.
12. **Bauform des Fingerchips.** Gedruckter Halter mit eingelegtem Chip, Befestigung am Finger.
13. **Gehäuseform und Befestigung am Postenschirm.**
14. **Kostenziel.** 25 € je Station bestätigen. Mit dem Board von Reichelt und dem Rest von Berrybase liegt die Schätzung bei etwa 23 bis 24 € (Preise vom 27.11.2026, siehe E19 und `hardware.md`). Darin stecken noch geschätzte 5 bis 6 € für Gehäuse, Draht und Kleinteile.

## Später

15. **Schreibschutz der Chips.**
16. **Feinere Zeitauflösung.** Ein Byte je Stempel ist dafür reserviert.
17. **Projekt-Webseite und öffentliches Repository.**
