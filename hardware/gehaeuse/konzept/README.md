# Konzeptbilder der Station

Dieser Ordner enthält eine Blender-Szene, die zeigt, wie die Station aussehen könnte. Sie ist **keine Konstruktion** und stammt vom 28.11.2026. Der konstruierte Entwurf v0.1 liegt seit dem 29.11.2026 eine Ebene höher in `hardware/gehaeuse/` und sieht anders aus.

## Was stimmt und was geschätzt ist

| Aus den Dokumenten übernommen | Für das Bild angenommen |
| --- | --- |
| Bauteile und ihre Maße: XIAO ESP32-C3, RC522 (40 × 60 mm), Rasterplatine (84 × 54 mm), 4 × AA | Außenmaße des Gehäuses: 170 × 80 × 41 mm, dazu 22 mm für die Öse |
| Leser im Deckel unter dem Stempelfeld, Kabel zur Platine | Anordnung: Platine links, Batterien rechts |
| Öse durch Deckel und Boden | Form und Lage der Öse |
| Postennummer gut sichtbar, Summer und LED ohne Gehäuseöffnung | Farben, Lichtfenster, Schriftzug |
| Befestigung für den Postenschirm | Aufnahme für einen Stab unter dem Gehäuse |

Die Postennummer 31 ist ein Beispiel.

## Bilder neu erzeugen

Nötig sind Blender (getestet mit 5.0) und Python mit Pillow. Die Schrift Inter wird unter `/usr/share/fonts/opentype/inter/` erwartet.

```bash
blender -b -P station_konzept.py -- hero /tmp/hero.png 192
python3 beschriftung.py hero /tmp/hero.png ../../../docs/bilder/station-konzept.png
```

Die Ansichten heißen `hero` (geschlossen), `posten` (am Postenständer mit Schirm) und `offen` (aufgeklappt, beschriftet). Die fertigen Bilder liegen in `docs/bilder/`.
