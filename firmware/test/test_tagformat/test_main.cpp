// Postenfuchs – Tests des Tag-Formats (M2)
// SPDX-License-Identifier: GPL-3.0-or-later
//
// Abnahme laut docs/roadmap.md: Die Tests decken Kopf, Stempel, vollen Chip,
// fremden Chip und beschädigte Einträge ab.
//
//   test_crc16.cpp   Prüfsummenverfahren
//   test_header.cpp  Kopf, fremder Chip
//   test_stamp.cpp   Stempel, Codes, beschädigte Einträge
//   test_chip.cpp    Abläufe an einem simulierten Chip, voller Chip

#include <unity.h>

#include "test_support.h"

void setUp() {}
void tearDown() {}

int main() {
    UNITY_BEGIN();
    run_crc16_tests();
    run_header_tests();
    run_stamp_tests();
    run_chip_tests();
    return UNITY_END();
}
