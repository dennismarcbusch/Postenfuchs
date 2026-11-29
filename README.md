# Postenfuchs

Ein offenes Postensystem für Orientierungslauf im Schulsport. Schulen sollen OL nah an der heutigen Wettkampfpraxis unterrichten können, ohne ein teures kommerzielles System zu kaufen.

**Stand:** Planung abgeschlossen, Tag-Format als getestete Bibliothek umgesetzt, erster Gehäuse-Entwurf konstruiert. Gebaut und gedruckt ist noch nichts. Dieses Repository ist noch nicht zum Nachbauen geeignet.

![Gehäuse der Station, Entwurf v0.1](docs/bilder/gehaeuse-entwurf.png)

Das Bild zeigt den ersten Gehäuse-Entwurf, gerendert aus der Konstruktion. Gedruckt ist er noch nicht, die Maße der Bauteile sind Annahmen.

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
- Gehäuse-Entwurf mit Druckdateien: `hardware/gehaeuse/README.md`
- Weitere Bilder: `docs/bilder/`
- Für die Arbeit mit Claude Code: `CLAUDE.md` und `START.md`
