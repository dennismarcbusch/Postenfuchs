// Postenfuchs – gemeinsame Hilfen für die Tests des Tag-Formats
// SPDX-License-Identifier: GPL-3.0-or-later
//
// Die erwarteten Bytes in den Tests sind nicht mit dieser Bibliothek
// berechnet, sondern unabhängig davon mit Python (binascii.crc_hqx mit
// Startwert 0xFFFF). Dieselben Beispiele stehen in docs/tag-format.md.

#pragma once

#include <algorithm>
#include <array>
#include <cstddef>
#include <cstdint>

#include <unity.h>

#include "tagformat.h"

// Vergleicht zwei Werte einer Aufzählung
#define ASSERT_ENUM_EQUAL(expected, actual) \
    TEST_ASSERT_EQUAL_INT(static_cast<int>(expected), static_cast<int>(actual))

namespace testsupport {

using namespace postenfuchs::tagformat;

// Beispiel-Seriennummer. UID0 = 0x04 ist die Herstellerkennung von NXP.
inline constexpr Uid kUid = {0x04, 0x5A, 0x3C, 0x92, 0xB1, 0x6E, 0x80};
// Ein zweiter Chip, der sich nur im letzten Byte unterscheidet
inline constexpr Uid kOtherUid = {0x04, 0x5A, 0x3C, 0x92, 0xB1, 0x6E, 0x81};

// 4.5.2027, 08:30:00 UTC
inline constexpr std::uint32_t kTime = 1809419400;

// Simulierter NTAG215 im Auslieferungszustand. Er kennt nur, was die Tests
// brauchen: Seiten lesen und einzelne Nutzseiten schreiben.
class FakeTag {
public:
    static constexpr std::size_t kPageCount = 135;

    explicit FakeTag(const Uid &uid) : uid_(uid) {
        // Seiten 0 bis 2: Seriennummer mit den Prüfbytes BCC0 und BCC1
        const std::uint8_t bcc0 = static_cast<std::uint8_t>(0x88 ^ uid[0] ^ uid[1] ^ uid[2]);
        const std::uint8_t bcc1 = static_cast<std::uint8_t>(uid[3] ^ uid[4] ^ uid[5] ^ uid[6]);
        setPage(0, {uid[0], uid[1], uid[2], bcc0});
        setPage(1, {uid[3], uid[4], uid[5], uid[6]});
        setPage(2, {bcc1, 0x48, 0x00, 0x00});
        // Seite 3: Capability Container, Seite 4: leere NDEF-Nachricht ab Werk
        setPage(3, {0xE1, 0x10, 0x3E, 0x00});
        setPage(4, {0x03, 0x00, 0xFE, 0x00});
    }

    const Uid &uid() const { return uid_; }

    // Wie der Schreibbefehl des Chips: genau eine Seite, nur im Nutzbereich.
    bool writePage(std::uint8_t page, const Page &data) {
        if (page < kHeaderPage || page > kLastUserPage) {
            ++refusedWrites_;
            return false;
        }
        setPage(page, data);
        return true;
    }

    Page readPage(std::uint8_t page) const {
        Page data{};
        std::copy_n(memory_.begin() + page * kPageSize, kPageSize, data.begin());
        return data;
    }

    const std::uint8_t *pages0And1() const { return memory_.data(); }

    HeaderBytes headerBytes() const {
        HeaderBytes bytes{};
        std::copy_n(memory_.begin() + kHeaderPage * kPageSize, kHeaderSize, bytes.begin());
        return bytes;
    }

    const std::uint8_t *stampArea() const { return memory_.data() + kFirstStampPage * kPageSize; }

    // Schreibversuche außerhalb des Nutzbereichs
    std::size_t refusedWrites() const { return refusedWrites_; }

    // Richtet den Chip ein: schreibt den Kopf auf die Seiten 4 bis 7.
    void format(const Header &header) {
        const HeaderBytes bytes = encodeHeader(uid_, header);
        for (std::size_t i = 0; i < kHeaderPageCount; ++i) {
            Page data{};
            std::copy_n(bytes.begin() + i * kPageSize, kPageSize, data.begin());
            writePage(static_cast<std::uint8_t>(kHeaderPage + i), data);
        }
    }

    // Stempelt wie die Station: ersten leeren Platz suchen, dann die zwei
    // Seiten in der geplanten Reihenfolge schreiben. Mit `writeLimit` unter 2
    // wird der Chip vorher weggezogen. Liefert true nur bei vollständigem
    // Stempel.
    bool stamp(const Stamp &value, std::size_t writeLimit = kStampPageCount) {
        const std::size_t slot = findFirstEmptySlot(stampArea());
        StampWrites writes;
        if (!planStampWrites(uid_, slot, value, writes)) {
            return false;
        }
        for (std::size_t i = 0; i < writes.size() && i < writeLimit; ++i) {
            if (!writePage(writes[i].page, writes[i].data)) {
                return false;
            }
        }
        return writeLimit >= writes.size();
    }

    // Löschen: bei allen belegten Plätzen die erste Seite mit Nullen
    // überschreiben. Die zweite Seite bleibt stehen.
    void clear() {
        for (std::size_t slot = 0; slot < kMaxStamps; ++slot) {
            if (!isSlotEmpty(stampArea(), slot)) {
                writePage(stampPage(slot), Page{});
            }
        }
    }

private:
    void setPage(std::size_t page, const Page &data) {
        std::copy(data.begin(), data.end(), memory_.begin() + page * kPageSize);
    }

    Uid uid_;
    std::array<std::uint8_t, kPageCount * kPageSize> memory_{};
    std::size_t refusedWrites_ = 0;
};

}  // namespace testsupport

// Jede Datei bringt ihre Tests in einer Funktion mit, test_main.cpp ruft sie auf.
void run_crc16_tests();
void run_header_tests();
void run_stamp_tests();
void run_chip_tests();
