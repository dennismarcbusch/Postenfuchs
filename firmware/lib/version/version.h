// Postenfuchs – Name und Version der Firmware
// SPDX-License-Identifier: GPL-3.0-or-later
//
// Ohne Hardwarebezug, damit Firmware und PC-Tests dieselben Angaben nutzen.

#pragma once

namespace postenfuchs {

// Name, mit dem sich die Firmware meldet
inline constexpr const char *kFirmwareName = "Postenfuchs";

// Version der Firmware, nicht die des Tag-Formats
inline constexpr const char *kFirmwareVersion = "0.0.1";

}  // namespace postenfuchs
