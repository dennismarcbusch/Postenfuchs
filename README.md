# Postenfuchs

Ein offenes Postensystem für Orientierungslauf im Schulsport. Schulen sollen OL nah an der heutigen Wettkampfpraxis unterrichten können, ohne ein teures kommerzielles System zu kaufen.

**Stand:** Planung abgeschlossen, Firmware-Projekt angelegt, Prototyp steht noch aus. Dieses Repository ist noch nicht zum Nachbauen geeignet.

![Konzeptbild der Station](docs/bilder/station-konzept.png)

Das Bild ist eine Konzeptstudie. Das Gehäuse ist noch nicht konstruiert.

## Prinzip

- Jeder Läufer trägt einen passiven NFC-Chip am Finger.
- An jedem Posten steht eine kleine, batteriebetriebene Station. Sie schreibt Postennummer und Zeit auf den Chip.
- Am Ziel werden die Chips ausgelesen. Laufzeit, Zwischenzeiten und Fehlstempel erscheinen im Browser.

## Leitlinien

- Eigenständig und offen lizenziert: Firmware unter GPL-3.0, Hardware-Unterlagen unter CERN-OHL-S, Anleitung unter CC BY-SA 4.0
- Nachbaubar mit wenig Löten, aus handelsüblichen Modulen, ohne eigens entworfene Platine
- Gehäuse und Bauhilfen aus dem 3D-Drucker
- Kein Internet, keine Cloud, keine Nutzerkonten

## Mehr

- Anforderungen: `docs/anforderungen.md`
- Fahrplan: `docs/roadmap.md`
- Firmware bauen und testen: `firmware/README.md`
- Lizenzen: `LICENSE.md`
- Weitere Konzeptbilder: `docs/bilder/`
- Für die Arbeit mit Claude Code: `CLAUDE.md` und `START.md`
