# Postenfuchs

Offenes, eigenständiges Postensystem für Orientierungslauf (OL) im Schulsport, nah an der Wettkampfpraxis. Dieses Repository enthält das erste Teilprojekt: die **reine RFID-Station**.

## Stand

- Planung abgeschlossen (Gespräch vom 26. und 27.11.2026). Noch keine Hardware gebaut.
- M0 steht bis auf das Laden auf das Board (28.11.2026): Git, Lizenzdateien, PlatformIO-Projekt in `firmware/`. Das leere Programm baut, der Platzhalter-Test läuft auf dem PC.
- Die offenen Punkte vor M0 und M1 sind seit dem 27.11.2026 geklärt (E15 bis E19 in `docs/entscheidungen.md`). Offen bleibt die Messung der Diode in M1.
- Die offenen Punkte vor M2 sind seit dem 28.11.2026 geklärt (E22 und E23), das Tag-Format steht als Entwurf v0.3.
- M2 ist umgesetzt (29.11.2026): Bibliothek `tagformat` in `firmware/lib/tagformat/` mit 47 Tests auf dem PC. Am echten Chip wird das Format erst in M3 erprobt.
- Gehäuse: Entwurf v0.1 in `hardware/gehaeuse/` (29.11.2026), mit build123d konstruiert (E26), Befestigung nach E27. Am Rechner geprüft, nicht gedruckt, Bauteilmaße sind Annahmen.
- Nächster Schritt: M1 in `docs/roadmap.md`, sobald die Bauteile da sind (Liste in `START.md`). Danach M3.
- Alle Zahlen zu Größe, Kosten, Laufzeit und Stempelzeit sind Schätzungen, solange sie nicht in `docs/messungen.md` stehen.

## Das System in Kürze

- Der Läufer trägt einen passiven NFC-Chip (NTAG215) am Finger.
- An jedem Posten steht eine batteriebetriebene Station. Sie schreibt Postennummer und Zeit auf den Chip.
- Rollen wie im Wettkampf: Löschen, Prüfen, Start, Posten, Ziel, Auslesen.
- Eine Auslesestation zeigt die Ergebnisse in einer Weboberfläche im Browser.
- Die Kernfunktion braucht kein WLAN und kein Internet.
- Einsatz: meist auf dem Schulgelände, 15 bis 20 Stationen, zusammen mit Postenschirmen.

## Feste Entscheidungen

Nicht ohne Rückfrage ändern. Begründungen und verworfene Alternativen stehen in `docs/entscheidungen.md`.

1. Eigenständiges Projekt: eigenes Tag-Format, eigene Firmware, eigene Auswertung. Kein Code und kein Format aus Sportiduino oder SportIdent.
2. Zuerst nur die Station. Das Handgerät ist ein späteres, getrenntes Projekt. Die QR-Option fürs Handy entfällt (E24).
3. Nachbau-Niveau: technikaffine Lehrkraft oder Schüler-AG, wenig Löten, keine eigens entworfene Platine, nur handelsübliche Module.
4. Aufbau auf lötbarer Platine im Breadboard-Raster, vorher identischer Steckbrett-Aufbau.
5. Drahtbrücken aus Schaltdraht von der Rolle, abgelängt und gebogen mit einer 3D-gedruckten Lehre.
6. Hardware: Seeed XIAO ESP32-C3, RC522 (13,56 MHz), DS3231, Summer, LED, 3D-gedrucktes Gehäuse.
7. Eine Firmware für alle Rollen. Rolle und Postennummer werden eingestellt, nicht programmiert.
8. Firmware-Installation per Browser, ohne Entwicklungsumgebung.
9. Export als CSV und IOF-XML.
10. Vorsorge für das Handgerät beschränkt sich auf drei Punkte: Typ-Feld im Tag-Format, quellenunabhängige Auswertung, feste Postennummern.
11. Ein Stempel belegt 8 Byte und trägt eine Prüfsumme. NTAG215 ist der einzige unterstützte Läufer-Chip.
12. Stromversorgung mit 4 × AA über eine Diode am 5-V-Eingang.
13. Projektname „Postenfuchs“. Das spätere Handgerät heißt „Postenfuchs Pfote“ (E25).
14. Lizenzen: Firmware GPL-3.0, Hardware-Unterlagen CERN-OHL-S (Version 2), Anleitung und Dokumentation CC BY-SA 4.0.
15. Bauteile von deutschen Händlern, bei Bedarf von mehreren Shops.
16. Öffentliches Repository: <https://github.com/dennismarcbusch/Postenfuchs>. Keine Namen, Läuferlisten oder Ergebnisse von Schülerinnen und Schülern einchecken.
17. Löschen und Prüfen sind eigene Rollen wie im Wettkampf. Die Startstation löscht und prüft nicht.
18. Tag-Format: Kennung „PF“, Prüfsumme CRC-16/CCITT-FALSE, die Seriennummer des Chips geht in die Prüfsummen von Kopf und Stempel ein.
19. Kostenziel: höchstens 25 € Material je Station, ohne Batterien.

## Nicht-Ziele

- Handgerät, QR-Scan per Handy, Live-Ergebnisse per Funk
- Kompatibilität zu SportIdent- oder Sportiduino-Hardware
- Eigene Platinenentwürfe
- Cloud-Dienste und Nutzerkonten

## Dokumente

| Datei | Inhalt |
| --- | --- |
| `START.md` | Einrichten des Projekts, erster Prompt, Einkaufsliste für den Prototyp |
| `docs/anforderungen.md` | Anforderungen an Station, Läufer-Tag, Firmware und Auswertung |
| `docs/entscheidungen.md` | Entscheidungen mit Begründung und verworfenen Alternativen |
| `docs/hardware.md` | Bauteile, Schätzpreise, Aufbau, Stromversorgung, Gehäuse, Druckhilfen |
| `docs/tag-format.md` | Entwurf des Tag-Formats (v0.3, als Bibliothek umgesetzt, noch nicht am Chip erprobt) |
| `docs/firmware-architektur.md` | Module, Zustände, Werkzeuge, Tests |
| `docs/roadmap.md` | Meilensteine mit Abnahmekriterien |
| `docs/offene-punkte.md` | Offene Entscheidungen mit Empfehlung |
| `docs/messungen.md` | Messwerte vom echten Aufbau (noch leer) |
| `docs/recherche.md` | Rechercheergebnisse mit Quellen |
| `docs/spaeter-handgeraet.md` | Kontext zum späteren Handgerät |
| `docs/glossar.md` | OL-Begriffe |
| `docs/bilder/` | Konzeptbilder der Station (`station-konzept*.png`, keine Konstruktion) und Bilder des Gehäuse-Entwurfs (`gehaeuse-entwurf*.png`) |
| `LICENSE.md` | Übersicht der Lizenzen für Firmware, Hardware-Unterlagen und Dokumentation |
| `firmware/README.md` | Einrichten, Befehle und Aufbau des Firmware-Projekts |
| `hardware/gehaeuse/README.md` | Gehäuse-Entwurf v0.1: Aufbau, Druckteile, Annahmen, Prüfung, offene Punkte |
| `hardware/gehaeuse/konzept/` | Blender-Skript und Beschriftung für die Konzeptbilder |

## Arbeitsweise

- Sprache: Dokumentation und Bedienoberfläche auf Deutsch. Bezeichner im Code auf Englisch, Kommentare auf Deutsch (E17).
- Kernlogik (Tag-Format, Auswertung) hardwareunabhängig halten und auf dem PC testen.
- Tag-Format nur mit erhöhter Versionsnummer ändern und `docs/tag-format.md` im selben Schritt pflegen.
- Fremde Bibliotheken erst nach Lizenzprüfung einbinden. Sie müssen mit GPL-3.0 vereinbar sein. Ergebnis in `docs/entscheidungen.md` festhalten.
- Messwerte vom echten Aufbau in `docs/messungen.md` eintragen und die Schätzungen in den Dokumenten ersetzen.
- Jede Änderung an der Verdrahtung zieht Anleitung, Ablänglehre und Bestückungsmaske nach. Alle drei entstehen aus derselben Verdrahtungsliste.
- Offene Punkte nicht stillschweigend entscheiden. In `docs/offene-punkte.md` nachsehen und nachfragen.
- Angaben zu Pins, Bibliotheken und Speicherlayouts in den Dokumenten sind ungeprüfte Vorschläge. Vor der Verwendung gegen Datenblatt und Pinout des gewählten Boards prüfen.
- Datenschutz: Chips tragen nur Nummern. Die Zuordnung zu Namen bleibt lokal in der Auswertung.

## Befehle

Werkzeugkette: PlatformIO Core (E20), installiert mit `pipx install platformio`. Alle Befehle im Ordner `firmware/` ausführen.

| Zweck | Befehl |
| --- | --- |
| Firmware für den XIAO bauen | `pio run` |
| Auf das Board laden (USB) | `pio run -t upload` |
| Serielle Ausgabe ansehen | `pio device monitor` |
| Tests der Kernlogik auf dem PC | `pio test -e native` |

Der erste Bau lädt Compiler und Arduino-Kern nach und dauert einige Minuten.

Gehäuse neu erzeugen (build123d in `hardware/.venv`, E26), im Ordner `hardware/gehaeuse/`:

```bash
../.venv/bin/python export.py
```

Das schreibt `druck/*.stl`, `cad/*.step` und `pruefbericht.md` und bricht mit Fehler ab, wenn eine Prüfung scheitert. Wie die Umgebung angelegt und die Bilder gerendert werden, steht in `hardware/gehaeuse/README.md`.

Konzeptbilder der Station neu rendern (Blender und Pillow nötig), im Ordner `hardware/gehaeuse/konzept/`:

```bash
blender -b -P station_konzept.py -- hero /tmp/hero.png 192
python3 beschriftung.py hero /tmp/hero.png ../../../docs/bilder/station-konzept.png
```
