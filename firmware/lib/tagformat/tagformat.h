// Postenfuchs – Tag-Format
// SPDX-License-Identifier: GPL-3.0-or-later
//
// Kopf und Stempel nach docs/tag-format.md, Entwurf v0.3 (Formatversion 3).
// Die Bibliothek kennt keine Hardware. Sie rechnet nur mit Bytes, die der
// Leser vom Chip geholt hat oder auf den Chip schreiben soll, und läuft
// deshalb auch auf dem PC.
//
// Wer das Format ändert, erhöht die Versionsnummer und pflegt
// docs/tag-format.md im selben Schritt.

#pragma once

#include <array>
#include <cstddef>
#include <cstdint>

namespace postenfuchs::tagformat {

// ---------------------------------------------------------------------------
// Speicher des Chips (NTAG215, geprüft gegen das NXP-Datenblatt Rev. 3.2)
// ---------------------------------------------------------------------------

// Eine Seite hat 4 Byte. Der Schreibbefehl schreibt genau eine Seite.
inline constexpr std::size_t kPageSize = 4;
// Seriennummer des Chips ohne Prüfbytes (UID0 bis UID6)
inline constexpr std::size_t kUidSize = 7;

// Kopf: Seiten 4 bis 7
inline constexpr std::uint8_t kHeaderPage = 4;
inline constexpr std::size_t kHeaderPageCount = 4;
inline constexpr std::size_t kHeaderSize = kHeaderPageCount * kPageSize;

// Stempel: ab Seite 8, je zwei Seiten, bis zur letzten Nutzseite 129
inline constexpr std::uint8_t kFirstStampPage = 8;
inline constexpr std::uint8_t kLastUserPage = 129;
inline constexpr std::size_t kStampPageCount = 2;
inline constexpr std::size_t kStampSize = kStampPageCount * kPageSize;
// Zahl der Stempelplätze auf einem NTAG215: 61
inline constexpr std::size_t kMaxStamps =
    (kLastUserPage - kFirstStampPage + 1) / kStampPageCount;
// Größe des Stempelbereichs in Byte: 488
inline constexpr std::size_t kStampAreaSize = kMaxStamps * kStampSize;

using Uid = std::array<std::uint8_t, kUidSize>;
using Page = std::array<std::uint8_t, kPageSize>;
using HeaderBytes = std::array<std::uint8_t, kHeaderSize>;
using StampBytes = std::array<std::uint8_t, kStampSize>;

// Holt die Seriennummer aus den Seiten 0 und 1 (8 Byte am Stück).
// Byte 3 der Seite 0 ist das Prüfbyte BCC0 und gehört nicht dazu.
Uid uidFromPages(const std::uint8_t *pages0And1);

// ---------------------------------------------------------------------------
// Kopf
// ---------------------------------------------------------------------------

// Kennung „PF“, an der die Station ein Tag dieses Systems erkennt
inline constexpr std::uint8_t kMagic0 = 0x50;
inline constexpr std::uint8_t kMagic1 = 0x46;
inline constexpr std::uint8_t kFormatVersion = 3;

enum class TagType : std::uint8_t {
    Runner = 1,       // Läufer
    ControlSign = 2,  // Postenschild (später, für das Handgerät)
    Teacher = 3,      // Lehrer
};

struct Header {
    TagType type = TagType::Runner;
    // Nummer, die auf dem Chip aufgedruckt ist
    std::uint16_t number = 0;
};

enum class HeaderStatus : std::uint8_t {
    Ok,
    // Kennung fehlt: fremder oder noch nicht eingerichteter Chip
    Foreign,
    // Kennung stimmt, aber die Formatversion ist nicht die dieser Firmware
    UnknownVersion,
    // Prüfsumme falsch: Kopf beschädigt oder von einem anderen Chip kopiert
    BadChecksum,
    // Prüfsumme stimmt, aber der Tag-Typ ist unbekannt
    UnknownType,
};

// Baut die 16 Byte der Seiten 4 bis 7. Reservierte Bytes sind 0.
HeaderBytes encodeHeader(const Uid &uid, const Header &header);

// Prüft die 16 Byte der Seiten 4 bis 7 in dieser Reihenfolge: Kennung,
// Formatversion, Prüfsumme, Tag-Typ. `header` wird nur bei Ok gefüllt.
// Reservierte Bytes werden nicht ausgewertet.
HeaderStatus decodeHeader(const Uid &uid, const HeaderBytes &bytes, Header &header);

// ---------------------------------------------------------------------------
// Codes
// ---------------------------------------------------------------------------

inline constexpr std::uint8_t kCodeEmpty = 0;
inline constexpr std::uint8_t kCodeCheck = 2;   // Prüfen
inline constexpr std::uint8_t kCodeStart = 3;   // Start
inline constexpr std::uint8_t kCodeFinish = 4;  // Ziel
inline constexpr std::uint8_t kFirstControlCode = 31;
inline constexpr std::uint8_t kLastControlCode = 254;

enum class CodeKind : std::uint8_t {
    Empty,     // 0, kein Stempel
    Check,     // Prüfen
    Start,
    Finish,    // Ziel
    Control,   // Posten 31 bis 254
    Reserved,  // 1, 5 bis 30 und 255
};

constexpr CodeKind codeKind(std::uint8_t code) {
    if (code == kCodeEmpty) return CodeKind::Empty;
    if (code == kCodeCheck) return CodeKind::Check;
    if (code == kCodeStart) return CodeKind::Start;
    if (code == kCodeFinish) return CodeKind::Finish;
    if (code >= kFirstControlCode && code <= kLastControlCode) return CodeKind::Control;
    return CodeKind::Reserved;
}

// ---------------------------------------------------------------------------
// Stempel
// ---------------------------------------------------------------------------

struct Stamp {
    std::uint8_t code = kCodeEmpty;
    // Sekunden seit 1.1.1970 UTC
    std::uint32_t time = 0;
};

enum class SlotStatus : std::uint8_t {
    // Die erste Seite besteht aus vier Nullbytes. Was auf der zweiten Seite
    // steht, spielt keine Rolle.
    Empty,
    Valid,
    // Prüfsumme falsch oder Code 0 bei belegter erster Seite
    Corrupt,
};

// Baut die 8 Byte eines Stempels. Liefert false und lässt `bytes`
// unverändert, wenn der Code leer oder reserviert ist.
bool encodeStamp(const Uid &uid, const Stamp &stamp, StampBytes &bytes);

// Liest die 8 Byte eines Platzes. Bei Valid und Corrupt enthält `stamp`
// Code und Zeit so, wie sie auf dem Chip stehen. Bei Corrupt sind sie nicht
// verlässlich und nur zum Anzeigen gedacht. Ein gültiger Stempel mit
// reserviertem Code bleibt Valid, die Auswertung entscheidet darüber.
SlotStatus decodeStamp(const Uid &uid, const StampBytes &bytes, Stamp &stamp);

// ---------------------------------------------------------------------------
// Stempelbereich
// ---------------------------------------------------------------------------
//
// `stampArea` zeigt auf ein Abbild des Speichers ab Seite 8 mit
// `slotCount` Plätzen zu je 8 Byte.

// Nummer der ersten Seite eines Platzes. Platz 0 beginnt auf Seite 8.
constexpr std::uint8_t stampPage(std::size_t slot) {
    return static_cast<std::uint8_t>(kFirstStampPage + slot * kStampPageCount);
}

bool isSlotEmpty(const std::uint8_t *stampArea, std::size_t slot);

// Erster leerer Platz. Liefert `slotCount`, wenn kein Platz frei ist.
std::size_t findFirstEmptySlot(const std::uint8_t *stampArea,
                               std::size_t slotCount = kMaxStamps);

// Für die Rolle Prüfen: true, wenn alle Plätze leer sind.
bool allSlotsEmpty(const std::uint8_t *stampArea, std::size_t slotCount = kMaxStamps);

struct SlotEntry {
    SlotStatus status = SlotStatus::Empty;
    Stamp stamp;
};

// Liest die Plätze der Reihe nach bis zum ersten leeren Platz, höchstens
// `capacity` Einträge. Beschädigte Einträge stehen als Corrupt in der Liste,
// danach wird weitergelesen. Liefert die Zahl der Einträge.
std::size_t readStamps(const Uid &uid, const std::uint8_t *stampArea, std::size_t slotCount,
                       SlotEntry *entries, std::size_t capacity);

// ---------------------------------------------------------------------------
// Schreiben
// ---------------------------------------------------------------------------

struct PageWrite {
    std::uint8_t page = 0;
    Page data{};
};

using StampWrites = std::array<PageWrite, kStampPageCount>;

// Die zwei Schreibvorgänge für einen Stempel in der vorgeschriebenen
// Reihenfolge: zuerst die zweite Seite, dann die erste. So bleibt der Platz
// leer, wenn der Chip nach dem ersten Schreibvorgang weggezogen wird.
// Liefert false, wenn der Platz außerhalb des Chips liegt (Chip voll) oder
// der Code leer oder reserviert ist.
bool planStampWrites(const Uid &uid, std::size_t slot, const Stamp &stamp, StampWrites &writes);

}  // namespace postenfuchs::tagformat
