# Firmware

Firmware der Postenfuchs-Station für den Seeed XIAO ESP32-C3. Stand M0: ein leeres Programm, das sich über USB meldet. Lizenz: GPL-3.0 oder später, siehe `LICENSE`.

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

## Aufbau

| Ordner | Inhalt |
| --- | --- |
| `src/` | Programm für die Station, darf Hardware ansteuern |
| `lib/` | Module, je ein Ordner. Kernlogik ohne Hardwarebezug, damit sie auf dem PC testbar ist |
| `test/` | Tests, laufen in der Umgebung `native` auf dem PC |
| `platformio.ini` | Umgebungen `xiao` (Board) und `native` (PC-Tests) |

Die geplanten Module stehen in `../docs/firmware-architektur.md`, die Meilensteine in `../docs/roadmap.md`.

## Regeln

- Bezeichner englisch, Kommentare deutsch (E17).
- Fremde Bibliotheken erst nach Lizenzprüfung einbinden. Sie müssen mit GPL-3.0 vereinbar sein.
- Pins erst verwenden, wenn die Zuordnung in M1 gegen das Pinout des XIAO geprüft ist.
