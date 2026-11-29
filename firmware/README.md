# Firmware

Firmware der Postenfuchs-Station für den Seeed XIAO ESP32-C3. Stand M2: Das Programm meldet sich über USB und steuert noch keine Hardware an. Das Tag-Format ist als Bibliothek umgesetzt und auf dem PC getestet. Lizenz: GPL-3.0 oder später, siehe `LICENSE`.

## Einrichten

PlatformIO Core einmalig installieren:

```bash
pipx install platformio
```

Beim ersten Bauen lädt PlatformIO Compiler und Arduino-Kern nach. Das dauert einige Minuten und braucht Internet.

## Befehle

Alle Befehle in diesem Ordner ausführen.

| Zweck | Befehl |
| --- | --- |
| Firmware für den XIAO bauen | `pio run` |
| Auf das Board laden (USB) | `pio run -t upload` |
| Serielle Ausgabe ansehen | `pio device monitor` |
| Tests der Kernlogik auf dem PC | `pio test -e native` |
| Nur die Tests des Tag-Formats | `pio test -e native -f test_tagformat` |

## Aufbau

| Ordner | Inhalt |
| --- | --- |
| `src/` | Programm für die Station, darf Hardware ansteuern |
| `lib/` | Module, je ein Ordner. Kernlogik ohne Hardwarebezug, damit sie auf dem PC testbar ist |
| `test/` | Tests, laufen in der Umgebung `native` auf dem PC |
| `platformio.ini` | Umgebungen `xiao` (Board) und `native` (PC-Tests) |

Die geplanten Module stehen in `../docs/firmware-architektur.md`, die Meilensteine in `../docs/roadmap.md`.

## Module

| Modul | Inhalt | Tests |
| --- | --- | --- |
| `lib/version/` | Name und Version der Firmware | `test/test_smoke/` |
| `lib/tagformat/` | Tag-Format nach `../docs/tag-format.md`: Prüfsumme (`crc16.h`), Kopf, Stempel, Stempelbereich, Schreibvorgänge für einen Stempel (`tagformat.h`) | `test/test_tagformat/` |

Die Tests des Tag-Formats arbeiten mit einem simulierten NTAG215 (`test/test_tagformat/test_support.h`). Die erwarteten Bytes sind unabhängig von der Bibliothek berechnet.

## Regeln

- Bezeichner englisch, Kommentare deutsch (E17).
- Fremde Bibliotheken erst nach Lizenzprüfung einbinden. Sie müssen mit GPL-3.0 vereinbar sein.
- Pins erst verwenden, wenn die Zuordnung in M1 gegen das Pinout des XIAO geprüft ist.
