// Postenfuchs – Tests der Stempel
// SPDX-License-Identifier: GPL-3.0-or-later

#include <cstdio>
#include <initializer_list>

#include <unity.h>

#include "crc16.h"
#include "test_support.h"

namespace {

using namespace testsupport;

// Setzt die Prüfsumme eines von Hand gebauten Stempels neu.
void fixChecksum(const Uid &uid, StampBytes &bytes) {
    const std::uint16_t crc =
        postenfuchs::crc16(bytes.data(), 6, postenfuchs::crc16(uid.data(), uid.size()));
    bytes[6] = static_cast<std::uint8_t>(crc >> 8);
    bytes[7] = static_cast<std::uint8_t>(crc & 0xFF);
}

void assertStampBytes(const StampBytes &expected, const Stamp &stamp) {
    StampBytes actual{};
    TEST_ASSERT_TRUE(encodeStamp(kUid, stamp, actual));
    TEST_ASSERT_EQUAL_HEX8_ARRAY(expected.data(), actual.data(), expected.size());
}

// Beispiel aus docs/tag-format.md: Posten 31 am 4.5.2027 um 08:30:00 UTC
void test_stamp_bytes_match_specification() {
    assertStampBytes({0x1F, 0x6B, 0xD9, 0x8C, 0x88, 0x00, 0xCD, 0x4C}, Stamp{31, kTime});
}

void test_stamp_bytes_of_special_codes_and_limits() {
    // Start eine Minute vorher
    assertStampBytes({0x03, 0x6B, 0xD9, 0x8C, 0x4C, 0x00, 0x06, 0xBB},
                     Stamp{kCodeStart, kTime - 60});
    // höchste Postennummer, größte Zeit
    assertStampBytes({0xFE, 0xFF, 0xFF, 0xFF, 0xFF, 0x00, 0xAC, 0x19}, Stamp{254, 0xFFFFFFFF});
    // Prüfen mit Zeit 0: Die erste Seite ist trotzdem nicht leer.
    assertStampBytes({0x02, 0x00, 0x00, 0x00, 0x00, 0x00, 0xEB, 0xD6}, Stamp{kCodeCheck, 0});
}

void test_stamp_checksum_depends_on_serial_number() {
    StampBytes bytes{};
    TEST_ASSERT_TRUE(encodeStamp(kOtherUid, Stamp{31, kTime}, bytes));
    TEST_ASSERT_EQUAL_HEX8(0x75, bytes[6]);
    TEST_ASSERT_EQUAL_HEX8(0x2D, bytes[7]);
}

void test_stamp_round_trip() {
    const std::uint8_t codes[] = {kCodeCheck, kCodeStart, kCodeFinish, 31, 100, 254};
    const std::uint32_t times[] = {0, 1, kTime, 0x7FFFFFFF, 0x80000000, 0xFFFFFFFF};
    for (const std::uint8_t code : codes) {
        for (const std::uint32_t time : times) {
            StampBytes bytes{};
            TEST_ASSERT_TRUE(encodeStamp(kUid, Stamp{code, time}, bytes));
            Stamp decoded;
            ASSERT_ENUM_EQUAL(SlotStatus::Valid, decodeStamp(kUid, bytes, decoded));
            TEST_ASSERT_EQUAL_UINT8(code, decoded.code);
            TEST_ASSERT_EQUAL_UINT32(time, decoded.time);
        }
    }
}

// Codetabelle aus docs/tag-format.md
void test_code_kinds() {
    ASSERT_ENUM_EQUAL(CodeKind::Empty, codeKind(0));
    ASSERT_ENUM_EQUAL(CodeKind::Reserved, codeKind(1));
    ASSERT_ENUM_EQUAL(CodeKind::Check, codeKind(2));
    ASSERT_ENUM_EQUAL(CodeKind::Start, codeKind(3));
    ASSERT_ENUM_EQUAL(CodeKind::Finish, codeKind(4));
    for (unsigned code = 5; code <= 30; ++code) {
        ASSERT_ENUM_EQUAL(CodeKind::Reserved, codeKind(static_cast<std::uint8_t>(code)));
    }
    for (unsigned code = 31; code <= 254; ++code) {
        ASSERT_ENUM_EQUAL(CodeKind::Control, codeKind(static_cast<std::uint8_t>(code)));
    }
    ASSERT_ENUM_EQUAL(CodeKind::Reserved, codeKind(255));
}

// Code 0 und reservierte Codes schreibt die Station nicht.
void test_empty_and_reserved_codes_are_not_written() {
    for (const std::uint8_t code : {std::uint8_t{0}, std::uint8_t{1}, std::uint8_t{5},
                                    std::uint8_t{30}, std::uint8_t{255}}) {
        StampBytes bytes;
        bytes.fill(0xAA);
        TEST_ASSERT_FALSE(encodeStamp(kUid, Stamp{code, kTime}, bytes));
        for (const std::uint8_t byte : bytes) {
            TEST_ASSERT_EQUAL_HEX8(0xAA, byte);
        }
    }
}

void test_zero_slot_is_empty() {
    Stamp decoded;
    ASSERT_ENUM_EQUAL(SlotStatus::Empty, decodeStamp(kUid, StampBytes{}, decoded));
}

// Leer heißt: erste Seite aus vier Nullbytes. Die zweite Seite darf einen Rest
// tragen, etwa von einem abgebrochenen oder gelöschten Stempel.
void test_slot_with_leftover_second_page_is_empty() {
    const StampBytes bytes = {0x00, 0x00, 0x00, 0x00, 0x88, 0x00, 0xCD, 0x4C};
    Stamp decoded;
    ASSERT_ENUM_EQUAL(SlotStatus::Empty, decodeStamp(kUid, bytes, decoded));
}

// Beschädigter Eintrag: Ein Byte für Byte kopierter Stempel passt nicht zur
// Seriennummer des anderen Chips.
void test_stamp_copied_to_other_chip_is_corrupt() {
    StampBytes bytes{};
    TEST_ASSERT_TRUE(encodeStamp(kUid, Stamp{31, kTime}, bytes));
    Stamp decoded;
    ASSERT_ENUM_EQUAL(SlotStatus::Corrupt, decodeStamp(kOtherUid, bytes, decoded));
}

// Beschädigter Eintrag: Jeder einzelne Bitfehler in den 8 Byte wird erkannt.
void test_any_single_bit_error_in_stamp_is_detected() {
    StampBytes good{};
    TEST_ASSERT_TRUE(encodeStamp(kUid, Stamp{31, kTime}, good));
    for (std::size_t bit = 0; bit < kStampSize * 8; ++bit) {
        StampBytes bytes = good;
        bytes[bit / 8] = static_cast<std::uint8_t>(bytes[bit / 8] ^ (1u << (bit % 8)));
        Stamp decoded;
        char message[32];
        std::snprintf(message, sizeof(message), "Bit %u", static_cast<unsigned>(bit));
        TEST_ASSERT_TRUE_MESSAGE(decodeStamp(kUid, bytes, decoded) == SlotStatus::Corrupt,
                                 message);
    }
}

// Beschädigter Eintrag: Die erste Seite wurde nur teilweise geschrieben.
void test_half_written_first_page_is_corrupt() {
    StampBytes bytes{};
    TEST_ASSERT_TRUE(encodeStamp(kUid, Stamp{31, kTime}, bytes));
    bytes[2] = 0x00;
    bytes[3] = 0x00;
    Stamp decoded;
    ASSERT_ENUM_EQUAL(SlotStatus::Corrupt, decodeStamp(kUid, bytes, decoded));
}

// Die Auswertung zeigt beschädigte Einträge an. Dafür liefert die Bibliothek
// Code und Zeit so, wie sie auf dem Chip stehen.
void test_corrupt_stamp_reports_raw_values() {
    StampBytes bytes{};
    TEST_ASSERT_TRUE(encodeStamp(kUid, Stamp{31, kTime}, bytes));
    bytes[7] = static_cast<std::uint8_t>(bytes[7] ^ 0x01);
    Stamp decoded;
    ASSERT_ENUM_EQUAL(SlotStatus::Corrupt, decodeStamp(kUid, bytes, decoded));
    TEST_ASSERT_EQUAL_UINT8(31, decoded.code);
    TEST_ASSERT_EQUAL_UINT32(kTime, decoded.time);
}

// Code 0 heißt leer. In einem belegten Platz ist er ungültig, auch mit
// passender Prüfsumme.
void test_code_zero_in_used_slot_is_corrupt() {
    StampBytes bytes = {0x00, 0x6B, 0xD9, 0x8C, 0x88, 0x00, 0x00, 0x00};
    fixChecksum(kUid, bytes);
    Stamp decoded;
    ASSERT_ENUM_EQUAL(SlotStatus::Corrupt, decodeStamp(kUid, bytes, decoded));
}

// Ein Stempel mit reserviertem Code und passender Prüfsumme könnte von einer
// späteren Sonderstation stammen. Er bleibt lesbar.
void test_reserved_code_with_valid_checksum_stays_readable() {
    StampBytes bytes = {0x05, 0x6B, 0xD9, 0x8C, 0x88, 0x00, 0x00, 0x00};
    fixChecksum(kUid, bytes);
    Stamp decoded;
    ASSERT_ENUM_EQUAL(SlotStatus::Valid, decodeStamp(kUid, bytes, decoded));
    TEST_ASSERT_EQUAL_UINT8(5, decoded.code);
    ASSERT_ENUM_EQUAL(CodeKind::Reserved, codeKind(decoded.code));
}

// Das reservierte Byte ist von der Prüfsumme gedeckt. Eine spätere feinere
// Zeitauflösung bleibt für diese Fassung lesbar, ein Bitfehler dort fällt auf.
void test_reserved_byte_is_covered_by_checksum() {
    StampBytes bytes{};
    TEST_ASSERT_TRUE(encodeStamp(kUid, Stamp{31, kTime}, bytes));
    TEST_ASSERT_EQUAL_HEX8(0x00, bytes[5]);
    bytes[5] = 0x7F;
    Stamp decoded;
    ASSERT_ENUM_EQUAL(SlotStatus::Corrupt, decodeStamp(kUid, bytes, decoded));
    fixChecksum(kUid, bytes);
    ASSERT_ENUM_EQUAL(SlotStatus::Valid, decodeStamp(kUid, bytes, decoded));
    TEST_ASSERT_EQUAL_UINT32(kTime, decoded.time);
}

}  // namespace

void run_stamp_tests() {
    UnitySetTestFile(__FILE__);
    RUN_TEST(test_stamp_bytes_match_specification);
    RUN_TEST(test_stamp_bytes_of_special_codes_and_limits);
    RUN_TEST(test_stamp_checksum_depends_on_serial_number);
    RUN_TEST(test_stamp_round_trip);
    RUN_TEST(test_code_kinds);
    RUN_TEST(test_empty_and_reserved_codes_are_not_written);
    RUN_TEST(test_zero_slot_is_empty);
    RUN_TEST(test_slot_with_leftover_second_page_is_empty);
    RUN_TEST(test_stamp_copied_to_other_chip_is_corrupt);
    RUN_TEST(test_any_single_bit_error_in_stamp_is_detected);
    RUN_TEST(test_half_written_first_page_is_corrupt);
    RUN_TEST(test_corrupt_stamp_reports_raw_values);
    RUN_TEST(test_code_zero_in_used_slot_is_corrupt);
    RUN_TEST(test_reserved_code_with_valid_checksum_stays_readable);
    RUN_TEST(test_reserved_byte_is_covered_by_checksum);
}
