// Postenfuchs – Tests des Kopfs
// SPDX-License-Identifier: GPL-3.0-or-later

#include <cstdio>

#include <unity.h>

#include "crc16.h"
#include "test_support.h"

namespace {

using namespace testsupport;

// Setzt die Prüfsumme eines von Hand gebauten Kopfs neu.
void fixChecksum(const Uid &uid, HeaderBytes &bytes) {
    const std::uint16_t crc =
        postenfuchs::crc16(bytes.data(), 8, postenfuchs::crc16(uid.data(), uid.size()));
    bytes[8] = static_cast<std::uint8_t>(crc >> 8);
    bytes[9] = static_cast<std::uint8_t>(crc & 0xFF);
}

// Beispiel aus docs/tag-format.md: Läufer-Chip Nummer 123
void test_header_bytes_match_specification() {
    const HeaderBytes expected = {0x50, 0x46, 0x03, 0x01, 0x00, 0x7B, 0x00, 0x00,
                                  0x13, 0xB0, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00};
    const HeaderBytes actual = encodeHeader(kUid, Header{TagType::Runner, 123});
    TEST_ASSERT_EQUAL_HEX8_ARRAY(expected.data(), actual.data(), expected.size());
}

void test_header_bytes_of_other_tag_types() {
    const HeaderBytes teacher = {0x50, 0x46, 0x03, 0x03, 0xFF, 0xFF, 0x00, 0x00,
                                 0xFB, 0x0A, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00};
    const HeaderBytes sign = {0x50, 0x46, 0x03, 0x02, 0x00, 0x00, 0x00, 0x00,
                              0xD5, 0x9B, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00};
    TEST_ASSERT_EQUAL_HEX8_ARRAY(teacher.data(),
                                 encodeHeader(kUid, Header{TagType::Teacher, 65535}).data(),
                                 teacher.size());
    TEST_ASSERT_EQUAL_HEX8_ARRAY(sign.data(),
                                 encodeHeader(kUid, Header{TagType::ControlSign, 0}).data(),
                                 sign.size());
}

// Die Seriennummer geht in die Prüfsumme ein: gleicher Inhalt, anderer Chip,
// andere Prüfsumme.
void test_header_checksum_depends_on_serial_number() {
    const HeaderBytes bytes = encodeHeader(kOtherUid, Header{TagType::Runner, 123});
    TEST_ASSERT_EQUAL_HEX8(0xF8, bytes[8]);
    TEST_ASSERT_EQUAL_HEX8(0x93, bytes[9]);
}

void test_header_round_trip() {
    const TagType types[] = {TagType::Runner, TagType::ControlSign, TagType::Teacher};
    const std::uint16_t numbers[] = {0, 1, 123, 0x1234, 65535};
    for (const TagType type : types) {
        for (const std::uint16_t number : numbers) {
            Header decoded;
            const HeaderStatus status =
                decodeHeader(kUid, encodeHeader(kUid, Header{type, number}), decoded);
            ASSERT_ENUM_EQUAL(HeaderStatus::Ok, status);
            ASSERT_ENUM_EQUAL(type, decoded.type);
            TEST_ASSERT_EQUAL_UINT16(number, decoded.number);
        }
    }
}

void test_tag_number_is_stored_high_byte_first() {
    const HeaderBytes bytes = encodeHeader(kUid, Header{TagType::Runner, 0x1234});
    TEST_ASSERT_EQUAL_HEX8(0x12, bytes[4]);
    TEST_ASSERT_EQUAL_HEX8(0x34, bytes[5]);
}

// Fremder Chip: neu ab Werk mit leerer NDEF-Nachricht auf Seite 4
void test_factory_fresh_chip_is_foreign() {
    const HeaderBytes bytes = {0x03, 0x00, 0xFE, 0x00};
    Header decoded;
    ASSERT_ENUM_EQUAL(HeaderStatus::Foreign, decodeHeader(kUid, bytes, decoded));
}

// Fremder Chip: Speicher ganz leer
void test_blank_chip_is_foreign() {
    Header decoded;
    ASSERT_ENUM_EQUAL(HeaderStatus::Foreign, decodeHeader(kUid, HeaderBytes{}, decoded));
}

// Fremder Chip: Beide Kennungsbytes müssen stimmen.
void test_wrong_identifier_is_foreign() {
    Header decoded;
    HeaderBytes bytes = encodeHeader(kUid, Header{TagType::Runner, 123});
    bytes[1] = 'L';
    ASSERT_ENUM_EQUAL(HeaderStatus::Foreign, decodeHeader(kUid, bytes, decoded));
    bytes = encodeHeader(kUid, Header{TagType::Runner, 123});
    bytes[0] = 'O';
    ASSERT_ENUM_EQUAL(HeaderStatus::Foreign, decodeHeader(kUid, bytes, decoded));
}

// Ein Byte für Byte auf einen anderen Chip kopierter Kopf ist ungültig.
void test_header_copied_to_other_chip_fails_checksum() {
    Header decoded;
    const HeaderBytes bytes = encodeHeader(kUid, Header{TagType::Runner, 123});
    ASSERT_ENUM_EQUAL(HeaderStatus::BadChecksum, decodeHeader(kOtherUid, bytes, decoded));
}

// Eine andere Formatversion wird als solche gemeldet, auch mit passender
// Prüfsumme und auch dann, wenn die Prüfsumme nicht passt.
void test_other_format_version_is_reported() {
    Header decoded;
    for (const std::uint8_t version : {std::uint8_t{2}, std::uint8_t{4}, std::uint8_t{0xFF}}) {
        HeaderBytes bytes = encodeHeader(kUid, Header{TagType::Runner, 123});
        bytes[2] = version;
        ASSERT_ENUM_EQUAL(HeaderStatus::UnknownVersion, decodeHeader(kUid, bytes, decoded));
        fixChecksum(kUid, bytes);
        ASSERT_ENUM_EQUAL(HeaderStatus::UnknownVersion, decodeHeader(kUid, bytes, decoded));
    }
}

void test_unknown_tag_type_is_reported() {
    Header decoded;
    for (const std::uint8_t type : {std::uint8_t{0}, std::uint8_t{4}, std::uint8_t{0xFF}}) {
        HeaderBytes bytes = encodeHeader(kUid, Header{TagType::Runner, 123});
        bytes[3] = type;
        fixChecksum(kUid, bytes);
        ASSERT_ENUM_EQUAL(HeaderStatus::UnknownType, decodeHeader(kUid, bytes, decoded));
    }
}

// Jeder einzelne Bitfehler in Kennung, Version, Typ, Nummer, den reservierten
// Bytes der Seite 5 oder der Prüfsumme wird erkannt.
void test_any_single_bit_error_in_header_is_detected() {
    const HeaderBytes good = encodeHeader(kUid, Header{TagType::Runner, 123});
    for (std::size_t bit = 0; bit < 10 * 8; ++bit) {
        HeaderBytes bytes = good;
        bytes[bit / 8] = static_cast<std::uint8_t>(bytes[bit / 8] ^ (1u << (bit % 8)));
        Header decoded;
        char message[32];
        std::snprintf(message, sizeof(message), "Bit %u", static_cast<unsigned>(bit));
        TEST_ASSERT_TRUE_MESSAGE(decodeHeader(kUid, bytes, decoded) != HeaderStatus::Ok, message);
    }
}

// Die reservierten Bytes hinter der Prüfsumme (Rest von Seite 6, Seite 7)
// werden nicht ausgewertet.
void test_reserved_bytes_after_checksum_are_ignored() {
    HeaderBytes bytes = encodeHeader(kUid, Header{TagType::Teacher, 7});
    for (std::size_t i = 10; i < bytes.size(); ++i) {
        bytes[i] = 0xFF;
    }
    Header decoded;
    ASSERT_ENUM_EQUAL(HeaderStatus::Ok, decodeHeader(kUid, bytes, decoded));
    ASSERT_ENUM_EQUAL(TagType::Teacher, decoded.type);
    TEST_ASSERT_EQUAL_UINT16(7, decoded.number);
}

void test_header_is_untouched_on_error() {
    Header decoded{TagType::Teacher, 4711};
    ASSERT_ENUM_EQUAL(HeaderStatus::BadChecksum,
                      decodeHeader(kOtherUid, encodeHeader(kUid, Header{TagType::Runner, 123}),
                                   decoded));
    ASSERT_ENUM_EQUAL(TagType::Teacher, decoded.type);
    TEST_ASSERT_EQUAL_UINT16(4711, decoded.number);
}

// Seite 0 trägt nach drei Bytes der Seriennummer das Prüfbyte BCC0.
void test_serial_number_from_pages_skips_check_byte() {
    const std::uint8_t pages[] = {0x04, 0x5A, 0x3C, 0xEA, 0x92, 0xB1, 0x6E, 0x80};
    const Uid uid = uidFromPages(pages);
    TEST_ASSERT_EQUAL_HEX8_ARRAY(kUid.data(), uid.data(), kUid.size());
}

}  // namespace

void run_header_tests() {
    UnitySetTestFile(__FILE__);
    RUN_TEST(test_header_bytes_match_specification);
    RUN_TEST(test_header_bytes_of_other_tag_types);
    RUN_TEST(test_header_checksum_depends_on_serial_number);
    RUN_TEST(test_header_round_trip);
    RUN_TEST(test_tag_number_is_stored_high_byte_first);
    RUN_TEST(test_factory_fresh_chip_is_foreign);
    RUN_TEST(test_blank_chip_is_foreign);
    RUN_TEST(test_wrong_identifier_is_foreign);
    RUN_TEST(test_header_copied_to_other_chip_fails_checksum);
    RUN_TEST(test_other_format_version_is_reported);
    RUN_TEST(test_unknown_tag_type_is_reported);
    RUN_TEST(test_any_single_bit_error_in_header_is_detected);
    RUN_TEST(test_reserved_bytes_after_checksum_are_ignored);
    RUN_TEST(test_header_is_untouched_on_error);
    RUN_TEST(test_serial_number_from_pages_skips_check_byte);
}
