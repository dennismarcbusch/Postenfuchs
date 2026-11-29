// Postenfuchs – Tests der Abläufe an einem simulierten Chip
// SPDX-License-Identifier: GPL-3.0-or-later

#include <algorithm>
#include <array>

#include <unity.h>

#include "test_support.h"

namespace {

using namespace testsupport;

using Entries = std::array<SlotEntry, kMaxStamps>;

// Liest alle Stempel des Chips wie die Auslesestation.
std::size_t readAll(const FakeTag &tag, Entries &entries) {
    return readStamps(tag.uid(), tag.stampArea(), kMaxStamps, entries.data(), entries.size());
}

void assertValidStamp(const SlotEntry &entry, std::uint8_t code, std::uint32_t time) {
    ASSERT_ENUM_EQUAL(SlotStatus::Valid, entry.status);
    TEST_ASSERT_EQUAL_UINT8(code, entry.stamp.code);
    TEST_ASSERT_EQUAL_UINT32(time, entry.stamp.time);
}

// Kapazität aus docs/tag-format.md: 61 Stempel auf den Seiten 8 bis 129
void test_capacity_matches_ntag215() {
    TEST_ASSERT_EQUAL_UINT(61, kMaxStamps);
    TEST_ASSERT_EQUAL_UINT(488, kStampAreaSize);
    TEST_ASSERT_EQUAL_UINT8(8, stampPage(0));
    TEST_ASSERT_EQUAL_UINT8(10, stampPage(1));
    // Der letzte Platz belegt die Seiten 128 und 129, die letzten Nutzseiten.
    TEST_ASSERT_EQUAL_UINT8(128, stampPage(kMaxStamps - 1));
}

// Fremder Chip: Ein neuer Chip ab Werk gehört noch nicht zum System.
void test_new_chip_from_factory_is_foreign() {
    const FakeTag tag(kUid);
    Header header;
    ASSERT_ENUM_EQUAL(HeaderStatus::Foreign, decodeHeader(tag.uid(), tag.headerBytes(), header));
}

void test_serial_number_is_read_from_first_pages() {
    const FakeTag tag(kUid);
    const Uid uid = uidFromPages(tag.pages0And1());
    TEST_ASSERT_EQUAL_HEX8_ARRAY(kUid.data(), uid.data(), kUid.size());
}

void test_formatted_chip_has_header_and_no_stamps() {
    FakeTag tag(kUid);
    tag.format(Header{TagType::Runner, 123});

    Header header;
    ASSERT_ENUM_EQUAL(HeaderStatus::Ok, decodeHeader(tag.uid(), tag.headerBytes(), header));
    ASSERT_ENUM_EQUAL(TagType::Runner, header.type);
    TEST_ASSERT_EQUAL_UINT16(123, header.number);

    TEST_ASSERT_TRUE(allSlotsEmpty(tag.stampArea()));
    TEST_ASSERT_EQUAL_UINT(0, findFirstEmptySlot(tag.stampArea()));
    Entries entries;
    TEST_ASSERT_EQUAL_UINT(0, readAll(tag, entries));
}

// Ein Lauf: Start, zwei Posten, Ziel. Stempel werden nur angehängt.
void test_stamps_are_appended_in_order() {
    FakeTag tag(kUid);
    tag.format(Header{TagType::Runner, 123});
    TEST_ASSERT_TRUE(tag.stamp(Stamp{kCodeStart, kTime}));
    TEST_ASSERT_TRUE(tag.stamp(Stamp{31, kTime + 95}));
    TEST_ASSERT_TRUE(tag.stamp(Stamp{47, kTime + 260}));
    TEST_ASSERT_TRUE(tag.stamp(Stamp{kCodeFinish, kTime + 411}));

    Entries entries;
    TEST_ASSERT_EQUAL_UINT(4, readAll(tag, entries));
    assertValidStamp(entries[0], kCodeStart, kTime);
    assertValidStamp(entries[1], 31, kTime + 95);
    assertValidStamp(entries[2], 47, kTime + 260);
    assertValidStamp(entries[3], kCodeFinish, kTime + 411);
    TEST_ASSERT_EQUAL_UINT(4, findFirstEmptySlot(tag.stampArea()));
    TEST_ASSERT_FALSE(allSlotsEmpty(tag.stampArea()));
}

// Schreibreihenfolge aus docs/tag-format.md: zuerst die zweite Seite.
void test_second_page_is_written_first() {
    StampBytes bytes{};
    TEST_ASSERT_TRUE(encodeStamp(kUid, Stamp{31, kTime}, bytes));
    StampWrites writes;
    TEST_ASSERT_TRUE(planStampWrites(kUid, 2, Stamp{31, kTime}, writes));

    // Platz 2 liegt auf den Seiten 12 und 13.
    TEST_ASSERT_EQUAL_UINT8(13, writes[0].page);
    TEST_ASSERT_EQUAL_HEX8_ARRAY(bytes.data() + kPageSize, writes[0].data.data(), kPageSize);
    TEST_ASSERT_EQUAL_UINT8(12, writes[1].page);
    TEST_ASSERT_EQUAL_HEX8_ARRAY(bytes.data(), writes[1].data.data(), kPageSize);
}

// Chip zu früh weggezogen, nur die zweite Seite ist geschrieben: Der Platz
// bleibt leer, der nächste Stempel überschreibt ihn sauber.
void test_abort_after_first_write_leaves_slot_empty() {
    FakeTag tag(kUid);
    tag.format(Header{TagType::Runner, 123});
    TEST_ASSERT_TRUE(tag.stamp(Stamp{kCodeStart, kTime}));

    TEST_ASSERT_FALSE(tag.stamp(Stamp{31, kTime + 95}, 1));
    TEST_ASSERT_EQUAL_UINT(1, findFirstEmptySlot(tag.stampArea()));
    Entries entries;
    TEST_ASSERT_EQUAL_UINT(1, readAll(tag, entries));

    TEST_ASSERT_TRUE(tag.stamp(Stamp{32, kTime + 140}));
    TEST_ASSERT_EQUAL_UINT(2, readAll(tag, entries));
    assertValidStamp(entries[0], kCodeStart, kTime);
    assertValidStamp(entries[1], 32, kTime + 140);
}

// Beschädigter Eintrag: Der Vorgang bricht während der ersten Seite ab, dort
// steht Datenmüll. Der Eintrag wird als ungültig gemeldet, frühere und spätere
// Stempel bleiben lesbar.
void test_torn_first_page_is_corrupt_and_reading_continues() {
    FakeTag tag(kUid);
    tag.format(Header{TagType::Runner, 123});
    TEST_ASSERT_TRUE(tag.stamp(Stamp{kCodeStart, kTime}));

    StampWrites writes;
    TEST_ASSERT_TRUE(planStampWrites(kUid, 1, Stamp{31, kTime + 95}, writes));
    TEST_ASSERT_TRUE(tag.writePage(writes[0].page, writes[0].data));
    Page torn = writes[1].data;
    torn[2] = 0x00;
    torn[3] = 0x00;
    TEST_ASSERT_TRUE(tag.writePage(writes[1].page, torn));

    // Der nächste Stempel landet hinter dem beschädigten Eintrag.
    TEST_ASSERT_EQUAL_UINT(2, findFirstEmptySlot(tag.stampArea()));
    TEST_ASSERT_TRUE(tag.stamp(Stamp{32, kTime + 140}));

    Entries entries;
    TEST_ASSERT_EQUAL_UINT(3, readAll(tag, entries));
    assertValidStamp(entries[0], kCodeStart, kTime);
    ASSERT_ENUM_EQUAL(SlotStatus::Corrupt, entries[1].status);
    assertValidStamp(entries[2], 32, kTime + 140);
}

// Voller Chip: Nach 61 Stempeln ist kein Platz mehr frei, es wird nicht
// geschrieben, und nichts landet außerhalb des Nutzbereichs.
void test_full_chip_takes_no_more_stamps() {
    FakeTag tag(kUid);
    tag.format(Header{TagType::Runner, 123});
    for (std::size_t i = 0; i < kMaxStamps; ++i) {
        const std::uint8_t code = static_cast<std::uint8_t>(kFirstControlCode + i);
        TEST_ASSERT_TRUE(tag.stamp(Stamp{code, kTime + static_cast<std::uint32_t>(i)}));
    }

    TEST_ASSERT_EQUAL_UINT(kMaxStamps, findFirstEmptySlot(tag.stampArea()));
    TEST_ASSERT_FALSE(tag.stamp(Stamp{200, kTime + 1000}));
    StampWrites writes;
    TEST_ASSERT_FALSE(planStampWrites(kUid, kMaxStamps, Stamp{200, kTime + 1000}, writes));
    TEST_ASSERT_EQUAL_UINT(0, tag.refusedWrites());

    // Alle 61 Stempel und der Kopf sind unverändert lesbar.
    Entries entries;
    TEST_ASSERT_EQUAL_UINT(kMaxStamps, readAll(tag, entries));
    for (std::size_t i = 0; i < kMaxStamps; ++i) {
        assertValidStamp(entries[i], static_cast<std::uint8_t>(kFirstControlCode + i),
                         kTime + static_cast<std::uint32_t>(i));
    }
    Header header;
    ASSERT_ENUM_EQUAL(HeaderStatus::Ok, decodeHeader(tag.uid(), tag.headerBytes(), header));
    // Die Seite hinter dem Nutzbereich (dynamische Sperrbytes) ist unberührt.
    const Page lockPage = tag.readPage(130);
    TEST_ASSERT_TRUE(std::all_of(lockPage.begin(), lockPage.end(),
                                 [](std::uint8_t byte) { return byte == 0; }));
}

// Löschen überschreibt nur die erste Seite jedes belegten Platzes. Danach ist
// der Chip leer und wieder verwendbar, obwohl die zweiten Seiten noch alte
// Reste tragen.
void test_cleared_chip_is_empty_and_reusable() {
    FakeTag tag(kUid);
    tag.format(Header{TagType::Runner, 123});
    TEST_ASSERT_TRUE(tag.stamp(Stamp{kCodeStart, kTime}));
    TEST_ASSERT_TRUE(tag.stamp(Stamp{31, kTime + 95}));
    TEST_ASSERT_TRUE(tag.stamp(Stamp{kCodeFinish, kTime + 200}));

    tag.clear();
    TEST_ASSERT_TRUE(allSlotsEmpty(tag.stampArea()));
    Entries entries;
    TEST_ASSERT_EQUAL_UINT(0, readAll(tag, entries));
    const Page leftover = tag.readPage(9);
    TEST_ASSERT_FALSE(std::all_of(leftover.begin(), leftover.end(),
                                  [](std::uint8_t byte) { return byte == 0; }));
    Header header;
    ASSERT_ENUM_EQUAL(HeaderStatus::Ok, decodeHeader(tag.uid(), tag.headerBytes(), header));

    TEST_ASSERT_TRUE(tag.stamp(Stamp{kCodeStart, kTime + 3600}));
    TEST_ASSERT_EQUAL_UINT(1, readAll(tag, entries));
    assertValidStamp(entries[0], kCodeStart, kTime + 3600);
}

// Rolle Prüfen: Alle Plätze müssen leer sein. Ein Rest hinter einem leeren
// Platz, etwa nach abgebrochenem Löschen, fällt auf.
void test_check_finds_stamp_behind_empty_slot() {
    FakeTag tag(kUid);
    tag.format(Header{TagType::Runner, 123});
    TEST_ASSERT_TRUE(tag.stamp(Stamp{kCodeStart, kTime}));
    TEST_ASSERT_TRUE(tag.stamp(Stamp{31, kTime + 95}));
    TEST_ASSERT_TRUE(tag.writePage(stampPage(0), Page{}));

    TEST_ASSERT_EQUAL_UINT(0, findFirstEmptySlot(tag.stampArea()));
    TEST_ASSERT_TRUE(isSlotEmpty(tag.stampArea(), 0));
    TEST_ASSERT_FALSE(isSlotEmpty(tag.stampArea(), 1));
    TEST_ASSERT_FALSE(allSlotsEmpty(tag.stampArea()));
}

// Fremder Chip: Ein Byte für Byte kopierter Chip trägt eine andere
// Seriennummer. Kopf und Stempel sind dort ungültig.
void test_copied_chip_is_detected() {
    FakeTag original(kUid);
    original.format(Header{TagType::Runner, 123});
    TEST_ASSERT_TRUE(original.stamp(Stamp{kCodeStart, kTime}));
    TEST_ASSERT_TRUE(original.stamp(Stamp{31, kTime + 95}));

    FakeTag copy(kOtherUid);
    for (std::size_t page = kHeaderPage; page <= kLastUserPage; ++page) {
        const std::uint8_t number = static_cast<std::uint8_t>(page);
        TEST_ASSERT_TRUE(copy.writePage(number, original.readPage(number)));
    }

    Header header;
    ASSERT_ENUM_EQUAL(HeaderStatus::BadChecksum,
                      decodeHeader(copy.uid(), copy.headerBytes(), header));
    Entries entries;
    TEST_ASSERT_EQUAL_UINT(2, readAll(copy, entries));
    ASSERT_ENUM_EQUAL(SlotStatus::Corrupt, entries[0].status);
    ASSERT_ENUM_EQUAL(SlotStatus::Corrupt, entries[1].status);
}

void test_reading_stops_at_capacity() {
    FakeTag tag(kUid);
    tag.format(Header{TagType::Runner, 123});
    for (std::uint8_t i = 0; i < 5; ++i) {
        TEST_ASSERT_TRUE(tag.stamp(Stamp{static_cast<std::uint8_t>(31 + i), kTime + i}));
    }
    std::array<SlotEntry, 3> entries;
    TEST_ASSERT_EQUAL_UINT(3, readStamps(tag.uid(), tag.stampArea(), kMaxStamps, entries.data(),
                                         entries.size()));
    assertValidStamp(entries[2], 33, kTime + 2);
}

}  // namespace

void run_chip_tests() {
    UnitySetTestFile(__FILE__);
    RUN_TEST(test_capacity_matches_ntag215);
    RUN_TEST(test_new_chip_from_factory_is_foreign);
    RUN_TEST(test_serial_number_is_read_from_first_pages);
    RUN_TEST(test_formatted_chip_has_header_and_no_stamps);
    RUN_TEST(test_stamps_are_appended_in_order);
    RUN_TEST(test_second_page_is_written_first);
    RUN_TEST(test_abort_after_first_write_leaves_slot_empty);
    RUN_TEST(test_torn_first_page_is_corrupt_and_reading_continues);
    RUN_TEST(test_full_chip_takes_no_more_stamps);
    RUN_TEST(test_cleared_chip_is_empty_and_reusable);
    RUN_TEST(test_check_finds_stamp_behind_empty_slot);
    RUN_TEST(test_copied_chip_is_detected);
    RUN_TEST(test_reading_stops_at_capacity);
}
