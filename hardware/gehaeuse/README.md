# Gehäuse der Station, Entwurf v0.1

Erster druckbarer Entwurf vom 29.11.2026. Er ist am Rechner konstruiert und geprüft, aber **noch nicht gedruckt**. Die Maße der Bauteile stammen aus Datenblättern und Händlerangaben, nicht vom echten Teil. Der Entwurf ist dem Meilenstein M7 vorgezogen und wird nach dem ersten Probedruck überarbeitet.

![Gehäuse, geschlossen](../../docs/bilder/gehaeuse-entwurf.png)

Weitere Bilder: [geöffnet](../../docs/bilder/gehaeuse-entwurf-offen.png), [Einzelteile](../../docs/bilder/gehaeuse-entwurf-einzelteile.png), [auf dem Stab](../../docs/bilder/gehaeuse-entwurf-stab.png).

## Aufbau

Der Gehäusekörper misst 167,4 × 76,4 × 40 mm. Mit Laschen und Schraubtürmen ist er 100,4 mm breit.

- **Innen nebeneinander:** links die Platine, rechts der Batteriehalter. Der Leser sitzt im Deckel über der Platine, weg von den Batterien.
- **Fuge:** Der Boden trägt eine Feder, der Deckel eine Nut mit einer 2-mm-Dichtschnur am Grund. Die Außenschürze des Deckels liegt außen über der Feder.
- **Schrauben außen:** Vier Schraubtürme sitzen außerhalb der Dichtung an den Längsseiten. Durch die Schraubenlöcher kann so kein Wasser ins Gehäuse laufen. Die Muttern werden von außen seitlich eingeschoben.
- **Gurtschlitze:** Vier Laschen auf Bodenhöhe nehmen Kabelbinder oder Klettband bis 15 mm Breite auf, für Zaun, Pfosten und Baum (E27).
- **Stabaufnahme:** Ein eigenes Druckteil, der Stabhalter, wird durch die Gurtschlitze unter den Boden geschraubt. Er nimmt einen Rundstab mit 20 mm auf und hat eine Öse für die Schnur des Postenschirms.
- **Sicherungsöse:** An einer Längsseite führt ein Schlitz von 16 × 5 mm durch Deckel und Boden. Ein Kabelbinder oder Drahtseil darin hält auch den Deckel zu.
- **Stempelfeld:** Zwei gravierte Ringe auf dem Deckel markieren die Antenne des Lesers.
- **Leuchtfenster:** Eine 5-mm-LED steckt in einer Fassung im Deckel und scheint durch 0,6 mm Wand.
- **Leser:** Er wird von der Gehäusemitte her in zwei Schienen im Deckel geschoben, die Rückseite liegt am Deckel an.

## Druckteile

Alle Teile sind für den Druck ohne Stützen ausgelegt und passen auf ein Bett von 180 × 180 mm. Werkstoff PETG oder ASA.

| Datei in `druck/` | Stück | Lage auf dem Bett | Hinweis |
| --- | --- | --- | --- |
| `boden.stl` | 1 | Boden unten | Die Mutterntaschen überbrücken 5,9 mm |
| `deckel.stl` | 1 | Oberseite unten | Die Gravuren liegen in der ersten Schicht |
| `platinenklammer.stl` | 2 | flach | |
| `nummernschild-31.stl` | 1 | flach | Farbwechsel bei 1,2 mm Höhe für helle Ziffern |
| `stabhalter.stl` | 1, nur für den Erdspieß | Rahmen unten, Rohr nach oben | |

Dieselben Teile liegen als STEP in `cad/`. Massiv gerechnet braucht der Boden bis zu 114 g PETG, der Deckel 63 g und der Stabhalter 36 g. Ein Slicer wird weniger ausweisen.

## Kleinteile je Station

| Teil | Stück | Wofür |
| --- | --- | --- |
| Zylinderschraube M3 × 16 | 4 | Deckel |
| Mutter M3 | 4 | Deckel, in den Schraubtürmen |
| Schraube M3 × 8 | 2 | Platinenklammern, formt ihr Gewinde im Kunststoff |
| Rundschnur 2 mm, Silikon oder Moosgummi | 0,5 m | Dichtung |
| Schraube M3 × 12, Mutter M3, Scheibe | je 4 | nur mit Stabhalter |
| Holzschraube 3 × 16 | 1 | nur mit Stabhalter, sichert den Stab |

## Annahmen, vor dem ersten Druck nachzumessen

Die Werte stehen am Anfang von `station.py`. Nach einer Änderung `export.py` neu ausführen.

| Bauteil | Angenommenes Maß | Quelle |
| --- | --- | --- |
| Lötbare Platine | 84 × 54 × 1,6 mm | Maß der Reichelt-Platine, Berrybase nennt keines |
| Bauteile über der Platine | höchstens 18 mm | Uhrmodul 15 × 13 × 14 mm auf Stiftleiste |
| Batteriehalter 4 × AA mit Schalter | 70 × 66 × 20 mm | übliches Maß der Bauform, die Händlerseite nennt keines |
| Leser RC522 | 60 × 40 × 1,6 mm | Händlerangabe 40 × 60 mm |
| Bauteile unter dem Leser | höchstens 4 mm | geschätzt |
| Antennenmitte des Lesers | 9 mm neben der Platinenmitte | geschätzt |
| Rundstab | 20 mm | Vorgabe, einstellbar |

## Was geprüft ist

`export.py` schreibt den Bericht `pruefbericht.md`. Geprüft ist am Rechner:

- Alle Druckteile sind gültige, geschlossene Körper.
- In der Baugruppe durchdringt sich nichts: Boden, Deckel, Platine, Batteriehalter, Leser, Schrauben, Muttern, Dichtschnur, Stabhalter.
- Der Einschubweg des Lesers im Deckel ist frei.
- Jedes Teil passt auf ein Bett von 180 × 180 mm.
- Die größte ebene Decke ohne Unterlage ist 6,4 mm breit.
- Die Deckelschraube erreicht die Mutter.

Nicht geprüft ist alles, was erst der Druck zeigt: Passungen, Dichtheit, Leseabstand durch den Deckel, Festigkeit der Laschen, Lautstärke des Summers im geschlossenen Gehäuse. Ein Slicer war nicht installiert, die Teile sind also auch noch nicht in Schichten zerlegt worden.

## Offen

- **Ein-Aus-Schalter:** Der Schalter des Batteriehalters liegt im Gehäuse. Zum Ein- und Ausschalten muss der Deckel ab. Siehe Punkt 20 in `docs/offene-punkte.md`.
- **Stabhalter als eigenes Teil:** Die Anforderungen nennen eine angeformte Befestigung. Eine angeformte Stabaufnahme unter dem Boden ließe sich nicht ohne Stützen drucken. Siehe Punkt 21.
- **Leser sichern:** Der Leser wird von der Gehäusemitte her in seine Schienen geschoben. Am offenen Ende hält ihn bisher nur ein Tropfen Heißkleber oder ein Klebestreifen.
- **Summer:** Es gibt keine Schallöffnung und keine dünne Stelle für den Summer. Seine Lage auf der Platine steht noch nicht fest.
- **Antenne des XIAO:** Die Folienantenne hat noch keinen festen Platz. Vorgesehen ist die Innenseite einer Längswand neben der Platine.

## Neu erzeugen

Einmalig die Python-Umgebung anlegen (build123d, E26):

```bash
python3 -m venv ../.venv
../.venv/bin/pip install -r ../requirements.txt
```

Druckdateien und Prüfbericht:

```bash
../.venv/bin/python export.py
```

Bilder (Blender und Pillow nötig), hier für die Ansicht `geschlossen`. Weitere Ansichten: `offen`, `explosion`, `stab`.

```bash
../.venv/bin/python export.py --bilder /tmp/teile
blender -b -P bilder/render.py -- /tmp/teile geschlossen /tmp/roh.png 144
python3 bilder/beschriftung.py geschlossen /tmp/roh.png ../../docs/bilder/gehaeuse-entwurf.png
```

## Dateien

| Datei | Inhalt |
| --- | --- |
| `station.py` | Maße und Konstruktion aller Teile |
| `export.py` | Prüfungen, Druckdateien, Teile für die Bilder |
| `pruefbericht.md` | Ergebnis der Prüfungen, von `export.py` geschrieben |
| `druck/` | STL in Drucklage |
| `cad/` | STEP derselben Teile |
| `bilder/` | Blender-Skript und Beschriftung |
| `konzept/` | ältere Konzeptbilder, keine Konstruktion |
