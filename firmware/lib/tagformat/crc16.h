// Postenfuchs – Prüfsumme CRC-16/CCITT-FALSE
// SPDX-License-Identifier: GPL-3.0-or-later
//
// Verfahren aus docs/tag-format.md, Abschnitt „Prüfsumme“ (E23):
// Polynom 0x1021, Startwert 0xFFFF, keine Spiegelung, kein abschließendes XOR.
// Prüfwert für die Zeichenfolge „123456789“: 0x29B1.

#pragma once

#include <cstddef>
#include <cstdint>

namespace postenfuchs {

// Startwert der Prüfsumme
inline constexpr std::uint16_t kCrc16Init = 0xFFFF;

// Rechnet die Prüfsumme über `length` Byte ab `data`.
// Mit `crc` lässt sich eine begonnene Prüfsumme fortsetzen, zum Beispiel
// erst über die Seriennummer und dann über die Nutzdaten.
constexpr std::uint16_t crc16(const std::uint8_t *data, std::size_t length,
                              std::uint16_t crc = kCrc16Init) {
    for (std::size_t i = 0; i < length; ++i) {
        crc = static_cast<std::uint16_t>(crc ^ (static_cast<std::uint16_t>(data[i]) << 8));
        for (int bit = 0; bit < 8; ++bit) {
            if ((crc & 0x8000) != 0) {
                crc = static_cast<std::uint16_t>((crc << 1) ^ 0x1021);
            } else {
                crc = static_cast<std::uint16_t>(crc << 1);
            }
        }
    }
    return crc;
}

}  // namespace postenfuchs
