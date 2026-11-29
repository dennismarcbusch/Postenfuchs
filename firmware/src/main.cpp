// Postenfuchs – Firmware der Station
// SPDX-License-Identifier: GPL-3.0-or-later
//
// Stand M2: Das Programm meldet sich über USB und steuert noch keine Hardware an.
// Das Tag-Format ist eingebunden, damit es für das Board mitgebaut wird.

#include <Arduino.h>

#include "tagformat.h"
#include "version.h"

namespace {

// Abstand der Lebenszeichen auf der seriellen Schnittstelle
const unsigned long kHeartbeatIntervalMs = 2000;

unsigned long lastHeartbeatMs = 0;

}  // namespace

void setup() {
    Serial.begin(115200);
}

void loop() {
    // Lebenszeichen, an dem sich nach dem Laden prüfen lässt, ob das Programm läuft
    const unsigned long now = millis();
    if (now - lastHeartbeatMs >= kHeartbeatIntervalMs) {
        lastHeartbeatMs = now;
        Serial.printf("%s %s, Tag-Format %u, Laufzeit %lu s\n", postenfuchs::kFirmwareName,
                      postenfuchs::kFirmwareVersion,
                      static_cast<unsigned>(postenfuchs::tagformat::kFormatVersion), now / 1000);
    }
}
