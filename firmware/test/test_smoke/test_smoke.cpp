// Postenfuchs – Platzhalter-Test
// SPDX-License-Identifier: GPL-3.0-or-later
//
// Prüft nur, dass die Testkette auf dem PC läuft und die Bibliotheken
// aus lib/ gefunden werden. Die Tests des Tag-Formats stehen in
// test_tagformat/.

#include <cstring>

#include <unity.h>

#include "version.h"

void setUp() {}
void tearDown() {}

// Die Firmware meldet sich mit dem Projektnamen.
void test_firmware_name_is_project_name() {
    TEST_ASSERT_EQUAL_STRING("Postenfuchs", postenfuchs::kFirmwareName);
}

// Die Version hat die Form x.y.z und ist nicht leer.
void test_firmware_version_is_not_empty() {
    TEST_ASSERT_TRUE(std::strlen(postenfuchs::kFirmwareVersion) >= 5);
}

int main() {
    UNITY_BEGIN();
    RUN_TEST(test_firmware_name_is_project_name);
    RUN_TEST(test_firmware_version_is_not_empty);
    return UNITY_END();
}
