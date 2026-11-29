// Postenfuchs – Tests der Prüfsumme
// SPDX-License-Identifier: GPL-3.0-or-later

#include <cstring>

#include <unity.h>

#include "crc16.h"
#include "test_support.h"

namespace {

using postenfuchs::crc16;

const std::uint8_t *asBytes(const char *text) {
    return reinterpret_cast<const std::uint8_t *>(text);
}

// Der Prüfwert aus docs/tag-format.md belegt das Verfahren CRC-16/CCITT-FALSE.
void test_crc16_check_value() {
    TEST_ASSERT_EQUAL_HEX16(0x29B1, crc16(asBytes("123456789"), 9));
}

// Ohne Daten bleibt der Startwert stehen.
void test_crc16_of_nothing_is_start_value() {
    TEST_ASSERT_EQUAL_HEX16(0xFFFF, crc16(nullptr, 0));
}

void test_crc16_known_values() {
    const std::uint8_t zero[] = {0x00};
    const std::uint8_t ones[] = {0xFF, 0xFF};
    TEST_ASSERT_EQUAL_HEX16(0xE1F0, crc16(zero, sizeof(zero)));
    TEST_ASSERT_EQUAL_HEX16(0x0000, crc16(ones, sizeof(ones)));
    TEST_ASSERT_EQUAL_HEX16(0x1ACE, crc16(testsupport::kUid.data(), testsupport::kUid.size()));
}

// Kopf und Stempel rechnen erst über die Seriennummer und setzen dann über
// die Nutzdaten fort. Das muss dasselbe ergeben wie ein Durchgang am Stück.
void test_crc16_can_be_continued() {
    const char *text = "123456789";
    const std::size_t length = std::strlen(text);
    for (std::size_t split = 0; split <= length; ++split) {
        const std::uint16_t first = crc16(asBytes(text), split);
        const std::uint16_t whole = crc16(asBytes(text) + split, length - split, first);
        TEST_ASSERT_EQUAL_HEX16(0x29B1, whole);
    }
}

}  // namespace

void run_crc16_tests() {
    UnitySetTestFile(__FILE__);
    RUN_TEST(test_crc16_check_value);
    RUN_TEST(test_crc16_of_nothing_is_start_value);
    RUN_TEST(test_crc16_known_values);
    RUN_TEST(test_crc16_can_be_continued);
}
