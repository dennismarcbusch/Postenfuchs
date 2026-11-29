# Prüfbericht zum Gehäuse, Entwurf v0.1

Erzeugt am 29.11.2026 von `export.py`. Der Bericht prüft nur die Geometrie. Die Maße der Bauteile sind Annahmen, gedruckt und zusammengebaut ist noch nichts.

Außenmaße des Gehäusekörpers: 167.4 × 76.4 × 40.0 mm, Innenraum 161.0 × 70.0 mm.

**Ergebnis:** keine Fehler gefunden.

## Druckteile

| Teil | Größe in Drucklage (mm) | Volumen (cm³) | PETG massiv (g) | Körper gültig |
| --- | --- | --- | --- | --- |
| `boden` | 167.4 × 100.4 × 30.0 | 90.0 | 114 | ja |
| `deckel` | 167.4 × 96.9 × 17.0 | 49.4 | 63 | ja |
| `platinenklammer` | 8.0 × 9.5 × 2.4 | 0.2 | 0 | ja |
| `nummernschild-31` | 50.0 × 30.0 × 2.0 | 1.9 | 2 | ja |
| `stabhalter` | 86.0 × 100.4 × 46.0 | 28.1 | 36 | ja |

Die Gramm-Angabe gilt für massiven Druck und ist damit eine Obergrenze.

## Durchdringungen in der Baugruppe

| Teil A | Teil B | gemeinsames Volumen (mm³) |
| --- | --- | --- |
| Boden | Deckel | 0.00 |
| Boden | Platine | 0.00 |
| Boden | Bauteile auf der Platine (Hüllraum) | 0.00 |
| Boden | Batteriehalter | 0.00 |
| Boden | Platinenklammern | 0.00 |
| Boden | Stabhalter | 0.00 |
| Boden | Schrauben | 0.00 |
| Boden | Muttern | 0.00 |
| Boden | Dichtschnur | 0.00 |
| Deckel | Leser | 0.00 |
| Deckel | Bauteile unter dem Leser (Hüllraum) | 0.00 |
| Deckel | Einschubweg des Lesers | 0.00 |
| Deckel | Bauteile auf der Platine (Hüllraum) | 0.00 |
| Deckel | Batteriehalter | 0.00 |
| Deckel | Schrauben | 0.00 |
| Deckel | Dichtschnur | 0.00 |
| Platinenklammern | Platine | 0.00 |
| Bauteile unter dem Leser (Hüllraum) | Bauteile auf der Platine (Hüllraum) | 0.00 |

## Höhen im Innenraum

- Oberkante der Bauteile auf der Platine: z = 27.0
- Unterkante der Bauteile am Leser: z = 32.8, Luft dazwischen 5.8 mm
- Oberkante Batteriehalter: z = 22.4, Niederhalter im Deckel ab z = 23.0
- Deckelschraube M3 × 16: Spitze bei z = 20.6, Mutter von z = 21.2 bis 23.6
- Dichtschnur 2 mm: 461 mm je Station, gepresst auf 1.3 bis 1.5 mm

## Überhänge in Drucklage

Flächen, die flacher als 45 Grad nach unten zeigen und nicht auf dem Bett liegen. „Spannweite“ ist die kürzere Seite der Fläche, über die der Drucker eine Brücke legen muss. Bei Ringen und Rahmen ist es die Breite der Linie.

| Teil | Höhe z (mm) | Anzahl | Spannweite (mm) | Länge (mm) | Art |
| --- | --- | --- | --- | --- | --- |
| `boden` | 24.0 | 4 | 5.9 | 8.4 | ebene Decke |
| `deckel` | 0.4 | 1 | 1.0 | 165.0 | ebene Decke |
| `deckel` | 0.4 | 2 | 1.2 | 120.6 | ebene Decke |
| `deckel` | 0.4 | 1 | 3.0 | 3.0 | ebene Decke |
| `deckel` | 3.4 | 4 | 6.4 | 6.4 | ebene Decke |
| `platinenklammer` | – | 0 | – | – | keine |
| `nummernschild-31` | – | 0 | – | – | keine |
| `stabhalter` | 16.0 | 1 | 4.0 | 4.3 | Rundung oder Schräge |
| `stabhalter` | 31.2 | 2 | 2.4 | 3.3 | Rundung oder Schräge |

Größte Spannweite einer ebenen Decke: 6.4 mm.
