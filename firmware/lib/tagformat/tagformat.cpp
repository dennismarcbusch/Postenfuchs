// Postenfuchs – Tag-Format
// SPDX-License-Identifier: GPL-3.0-or-later

#include "tagformat.h"

#include <algorithm>

#include "crc16.h"

namespace postenfuchs::tagformat {

namespace {

// Die Bibliothek rechnet mit dem Verfahren, das in docs/tag-format.md steht.
constexpr std::uint8_t kCrcCheckInput[] = {'1', '2', '3', '4', '5', '6', '7', '8', '9'};
static_assert(crc16(kCrcCheckInput, sizeof(kCrcCheckInput)) == 0x29B1,
              "crc16 ist nicht CRC-16/CCITT-FALSE");
static_assert(kMaxStamps == 61, "Ein NTAG215 fasst in diesem Format 61 Stempel");

// Lage der Felder im Kopf (Byte ab Seite 4)
constexpr std::size_t kHeaderVersionOffset = 2;
constexpr std::size_t kHeaderTypeOffset = 3;
constexpr std::size_t kHeaderNumberOffset = 4;
// Die Prüfsumme deckt die Seiten 4 und 5 und steht am Anfang von Seite 6.
constexpr std::size_t kHeaderCrcLength = 8;
constexpr std::size_t kHeaderCrcOffset = 8;

// Lage der Felder im Stempel
constexpr std::size_t kStampTimeOffset = 1;
// Die Prüfsumme deckt Code, Zeit und das reservierte Byte.
constexpr std::size_t kStampCrcLength = 6;
constexpr std::size_t kStampCrcOffset = 6;

// Prüfsumme über die Seriennummer, gefolgt von den Nutzdaten
std::uint16_t boundCrc(const Uid &uid, const std::uint8_t *data, std::size_t length) {
    const std::uint16_t uidCrc = crc16(uid.data(), uid.size());
    return crc16(data, length, uidCrc);
}

std::uint16_t readBigEndian16(const std::uint8_t *bytes) {
    return static_cast<std::uint16_t>((bytes[0] << 8) | bytes[1]);
}

void writeBigEndian16(std::uint8_t *bytes, std::uint16_t value) {
    bytes[0] = static_cast<std::uint8_t>(value >> 8);
    bytes[1] = static_cast<std::uint8_t>(value & 0xFF);
}

bool isKnownTagType(std::uint8_t value) {
    return value == static_cast<std::uint8_t>(TagType::Runner) ||
           value == static_cast<std::uint8_t>(TagType::ControlSign) ||
           value == static_cast<std::uint8_t>(TagType::Teacher);
}

// Nur diese Codes schreibt eine Station.
bool isWritableCode(std::uint8_t code) {
    const CodeKind kind = codeKind(code);
    return kind != CodeKind::Empty && kind != CodeKind::Reserved;
}

bool isPageZero(const std::uint8_t *page) {
    return std::all_of(page, page + kPageSize, [](std::uint8_t byte) { return byte == 0; });
}

}  // namespace

Uid uidFromPages(const std::uint8_t *pages0And1) {
    // Seite 0: UID0, UID1, UID2, BCC0. Seite 1: UID3 bis UID6.
    return Uid{pages0And1[0], pages0And1[1], pages0And1[2], pages0And1[4],
               pages0And1[5], pages0And1[6], pages0And1[7]};
}

HeaderBytes encodeHeader(const Uid &uid, const Header &header) {
    HeaderBytes bytes{};
    bytes[0] = kMagic0;
    bytes[1] = kMagic1;
    bytes[kHeaderVersionOffset] = kFormatVersion;
    bytes[kHeaderTypeOffset] = static_cast<std::uint8_t>(header.type);
    writeBigEndian16(&bytes[kHeaderNumberOffset], header.number);
    writeBigEndian16(&bytes[kHeaderCrcOffset], boundCrc(uid, bytes.data(), kHeaderCrcLength));
    return bytes;
}

HeaderStatus decodeHeader(const Uid &uid, const HeaderBytes &bytes, Header &header) {
    if (bytes[0] != kMagic0 || bytes[1] != kMagic1) {
        return HeaderStatus::Foreign;
    }
    // Die Version kommt vor der Prüfsumme: Eine spätere Version darf die
    // Prüfsumme anders bilden und soll trotzdem als solche erkannt werden.
    if (bytes[kHeaderVersionOffset] != kFormatVersion) {
        return HeaderStatus::UnknownVersion;
    }
    if (readBigEndian16(&bytes[kHeaderCrcOffset]) !=
        boundCrc(uid, bytes.data(), kHeaderCrcLength)) {
        return HeaderStatus::BadChecksum;
    }
    if (!isKnownTagType(bytes[kHeaderTypeOffset])) {
        return HeaderStatus::UnknownType;
    }
    header.type = static_cast<TagType>(bytes[kHeaderTypeOffset]);
    header.number = readBigEndian16(&bytes[kHeaderNumberOffset]);
    return HeaderStatus::Ok;
}

bool encodeStamp(const Uid &uid, const Stamp &stamp, StampBytes &bytes) {
    if (!isWritableCode(stamp.code)) {
        return false;
    }
    StampBytes result{};
    result[0] = stamp.code;
    result[kStampTimeOffset] = static_cast<std::uint8_t>(stamp.time >> 24);
    result[kStampTimeOffset + 1] = static_cast<std::uint8_t>((stamp.time >> 16) & 0xFF);
    result[kStampTimeOffset + 2] = static_cast<std::uint8_t>((stamp.time >> 8) & 0xFF);
    result[kStampTimeOffset + 3] = static_cast<std::uint8_t>(stamp.time & 0xFF);
    // Byte 5 ist für eine feinere Zeitauflösung reserviert und bleibt 0.
    writeBigEndian16(&result[kStampCrcOffset], boundCrc(uid, result.data(), kStampCrcLength));
    bytes = result;
    return true;
}

SlotStatus decodeStamp(const Uid &uid, const StampBytes &bytes, Stamp &stamp) {
    if (isPageZero(bytes.data())) {
        return SlotStatus::Empty;
    }
    stamp.code = bytes[0];
    stamp.time = (static_cast<std::uint32_t>(bytes[kStampTimeOffset]) << 24) |
                 (static_cast<std::uint32_t>(bytes[kStampTimeOffset + 1]) << 16) |
                 (static_cast<std::uint32_t>(bytes[kStampTimeOffset + 2]) << 8) |
                 static_cast<std::uint32_t>(bytes[kStampTimeOffset + 3]);
    if (readBigEndian16(&bytes[kStampCrcOffset]) != boundCrc(uid, bytes.data(), kStampCrcLength)) {
        return SlotStatus::Corrupt;
    }
    // Code 0 heißt leer. Steht er in einem belegten Platz, ist der Eintrag
    // ungültig, auch wenn die Prüfsumme passt.
    if (stamp.code == kCodeEmpty) {
        return SlotStatus::Corrupt;
    }
    return SlotStatus::Valid;
}

bool isSlotEmpty(const std::uint8_t *stampArea, std::size_t slot) {
    return isPageZero(stampArea + slot * kStampSize);
}

std::size_t findFirstEmptySlot(const std::uint8_t *stampArea, std::size_t slotCount) {
    for (std::size_t slot = 0; slot < slotCount; ++slot) {
        if (isSlotEmpty(stampArea, slot)) {
            return slot;
        }
    }
    return slotCount;
}

bool allSlotsEmpty(const std::uint8_t *stampArea, std::size_t slotCount) {
    for (std::size_t slot = 0; slot < slotCount; ++slot) {
        if (!isSlotEmpty(stampArea, slot)) {
            return false;
        }
    }
    return true;
}

std::size_t readStamps(const Uid &uid, const std::uint8_t *stampArea, std::size_t slotCount,
                       SlotEntry *entries, std::size_t capacity) {
    std::size_t count = 0;
    for (std::size_t slot = 0; slot < slotCount && count < capacity; ++slot) {
        StampBytes bytes{};
        std::copy_n(stampArea + slot * kStampSize, kStampSize, bytes.begin());
        SlotEntry entry;
        entry.status = decodeStamp(uid, bytes, entry.stamp);
        if (entry.status == SlotStatus::Empty) {
            break;
        }
        entries[count] = entry;
        ++count;
    }
    return count;
}

bool planStampWrites(const Uid &uid, std::size_t slot, const Stamp &stamp, StampWrites &writes) {
    if (slot >= kMaxStamps) {
        return false;
    }
    StampBytes bytes{};
    if (!encodeStamp(uid, stamp, bytes)) {
        return false;
    }
    const std::uint8_t firstPage = stampPage(slot);
    // Zuerst die zweite Seite mit Zeit-Rest und Prüfsumme ...
    writes[0].page = static_cast<std::uint8_t>(firstPage + 1);
    std::copy_n(bytes.begin() + kPageSize, kPageSize, writes[0].data.begin());
    // ... dann die erste Seite mit dem Code. Erst sie macht den Platz belegt.
    writes[1].page = firstPage;
    std::copy_n(bytes.begin(), kPageSize, writes[1].data.begin());
    return true;
}

}  // namespace postenfuchs::tagformat
