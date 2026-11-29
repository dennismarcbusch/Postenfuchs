# Später: Handgerät

Diese Datei hält den Stand der Planung zum späteren Handgerät fest. Es heißt „Postenfuchs Pfote“ (E25 in `entscheidungen.md`). Die Datei gehört nicht zum Umfang der Station. Alle Zahlen sind Schätzungen.

## Wofür

Für feste Postennetze, zum Beispiel in der Stadt Lichtenfels oder in Coburg. Dort bleiben passive Postenschilder dauerhaft hängen, Aufbau und Einsammeln entfallen.

## Handgerät (umgekehrtes Prinzip)

- Passive NFC-Chips sitzen an den Posten, der Leser läuft mit.
- Das Gerät liest das Postenschild, speichert Nummer und Zeit im eigenen Flash und piept.
- Jedes Gerät misst seine eigene Laufzeit. Ein Zeitabgleich zwischen Geräten entfällt.
- Am Ziel überträgt das Gerät seine Daten per Funk an eine Auslesestation.
- Es wird nur gelesen, nie auf den Chip geschrieben. Der heikle Schreibvorgang entfällt.

Schätzwerte aus der Planung:

| Größe | Wert |
| --- | --- |
| Maße | etwa 66 × 42 × 16 mm |
| Gewicht | etwa 40 g |
| Material je Gerät | 15–25 € |
| Akku | LiPo 400 mAh, etwa 8 Stunden |
| Satz aus 16 Geräten mit Schildern und Ladetechnik | 350–500 € |

Schwachstellen: Sturz, Nässe, LiPo in Schülerhand, Chips auf Metall brauchen On-Metal-Ausführung, Schilder müssen schreibgeschützt sein.

### Stromversorgung ohne LiPo (Idee vom 29.11.2026, nicht entschieden)

- Knopfzellen scheiden aus. Eine CR2032 hat rund 220 mAh und ist für etwa 0,2 mA Entladestrom ausgelegt. Das Gerät braucht rund 50 mA, beim Funken kurzzeitig ein Mehrfaches.
- Alternative: zwei AAA-Zellen mit Aufwärtswandler auf 3,3 V. Keine Ladetechnik, Zellen in Sekunden getauscht, NiMH oder Alkaline.
- Folge: Das Gerät wird länger und schwerer. Schätzung: etwa 85 × 42 × 16 mm und 55 g, Laufzeit rund 10 Stunden.
- Zu prüfen: Der Wandler muss die Stromspitzen beim Funken liefern. Fertige Module unterscheiden sich darin stark. Zwei Zellen sind dafür günstiger als eine.
- Kosten (Schätzung vom 29.11.2026): 12 bis 24 € Material je Gerät ohne Zellen, mit zwei NiMH-Zellen 15 bis 29 €. Größter Hebel ist der Wandler: Billigmodule um 1,50 €, Markenmodule um 7 €. Ohne LiPo genügt ein ESP32-C3-Board ohne Ladechip.

## Was die Station dafür vorbereitet

1. Tag-Format mit Typ-Feld, das Postenschilder schon kennt.
2. Auswertung, die Stempellisten aus jeder Quelle verarbeitet.
3. Feste Postennummern auf Postenschirm, Station und Postenschild.

## Verworfen

- Ein Kombigerät, das Station und Handgerät in einem ist (etwa 90 × 42 × 17 mm, 20–30 € Material). Es wird nicht weiterverfolgt.
- Die QR-Option fürs Handy: ein QR-Code neben dem NFC-Chip auf jedem Postenschild. Sie entfällt seit dem 29.11.2026 (E24 in `entscheidungen.md`).

## Für ein Stadtnetz zusätzlich zu klären

Genehmigungen, Pflege der Schilder, Schutz vor Vandalismus.
