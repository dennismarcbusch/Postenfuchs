"""Postenfuchs – Gehäuse der Station, Entwurf v0.1

SPDX-License-Identifier: CERN-OHL-S-2.0

Parametrische Konstruktion mit build123d. Alle Maße in Millimetern.

Koordinaten der Baugruppe: Ursprung in der Mitte des Gehäusekörpers, x entlang
der Länge, y entlang der Breite, z = 0 an der Unterseite des Bodens. Die
Platine liegt bei negativem x, der Batteriehalter bei positivem x.

Die Maße der Bauteile sind Annahmen aus Datenblättern und Händlerangaben. Sie
sind nicht am echten Teil gemessen. Vor dem ersten Druck nachmessen und die
Werte im Abschnitt „Bauteile“ anpassen.
"""

from __future__ import annotations

from pathlib import Path

from build123d import (
    Align,
    Box,
    Cylinder,
    FontStyle,
    Plane,
    Polygon,
    Pos,
    RectangleRounded,
    RegularPolygon,
    Rot,
    SlotOverall,
    Text,
    extrude,
)

VERSION = "0.1"

# ---------------------------------------------------------------------------
# Bauteile (Annahmen, nicht gemessen)
# ---------------------------------------------------------------------------

# Lötbare Platine im Breadboard-Raster, 400 Kontakte. Maß der Reichelt-Platine,
# die Berrybase-Seite nennt keines.
PCB_L, PCB_W, PCB_T = 84.0, 54.0, 1.6
# Höchstes Bauteil über der Platine: Uhrmodul (15 × 13 × 14 mm) auf Stiftleiste
PCB_STACK = 18.0
# Batteriehalter 4 × AA, geschlossen, mit Schalter. Die Händlerseite nennt
# keine Maße, der Wert ist das übliche Maß dieser Bauform.
BATT_L, BATT_W, BATT_H = 70.0, 66.0, 20.0
# Leser RC522: 40 × 60 mm laut Händler
READER_L, READER_W, READER_T = 60.0, 40.0, 1.6
# Bauteile und Lötstellen auf der Bestückungsseite des Lesers
READER_PARTS = 4.0
# Die Antenne sitzt nicht mittig auf dem Leser, sondern zum Ende ohne Stiftleiste hin.
READER_ANTENNA_OFFSET = 9.0
# Rundstab für den Erdspieß
STAKE_D = 20.0

# ---------------------------------------------------------------------------
# Gehäuse
# ---------------------------------------------------------------------------

WALL = 3.2          # Seitenwand
FLOOR = 2.4         # Boden
LID_TOP = 1.6       # Deckelplatte, auch über dem Stempelfeld
CORNER_R = 7.0      # Eckradius außen
GAP = 0.5           # Luft um die Bauteile
FIT = 0.25          # Fügespalt zwischen Boden und Deckel
END_MARGIN = 1.5    # Abstand der Bauteiltaschen zur Wand
DIVIDER = 2.0       # Steg zwischen Platine und Batteriehalter

INNER_L = 2 * END_MARGIN + (PCB_L + 2 * GAP) + DIVIDER + (BATT_L + 2 * GAP)
INNER_W = BATT_W + 2 * GAP + 2 * END_MARGIN
OUTER_L = INNER_L + 2 * WALL
OUTER_W = INNER_W + 2 * WALL

SHOULDER_Z = 27.0   # Oberkante der Außenwand des Bodens
TONGUE_H = 3.0      # Feder des Bodens, greift in die Nut des Deckels
TONGUE_Z = SHOULDER_Z + TONGUE_H
TOTAL_H = 40.0      # Gesamthöhe mit Deckel
LID_INNER_Z = TOTAL_H - LID_TOP

SKIRT_T = 1.3       # Außenschürze des Deckels, liegt außen über der Feder
LIP_T = 1.2         # Innenlippe des Deckels
RIM_T = WALL + FIT + LIP_T
LID_GAP = 0.2       # Luft zwischen Schürze und Schulter, damit die Dichtschnur trägt
LID_BOTTOM_Z = SHOULDER_Z + LID_GAP
SEAL_D = 2.0        # Rundschnur als Dichtung
SEAL_SPACE = 1.5    # Platz für die gepresste Dichtschnur über der Feder
GROOVE_Z = TONGUE_Z + SEAL_SPACE
LIP_BOTTOM_Z = SHOULDER_Z + 1.0

# Schraubtürme außen an den Längsseiten, M3 × 16 mit Mutter
TOWER_X = 58.0
TOWER_R = 5.0
TOWER_OFFSET = 4.5      # Turmmitte außerhalb der Wand
SCREW_D = 3.4           # Durchgangsloch M3
SCREW_HEAD_D = 6.4
SCREW_HEAD_H = 3.4
SCREW_L = 16.0
NUT_AF = 5.9            # Schlüsselweite M3 mit Luft
NUT_H = 2.8             # Höhe der Mutterntasche
NUT_ROOF = 3.0          # Material über der Mutter
NUT_Z = SHOULDER_Z - NUT_ROOF - NUT_H

# Laschen mit Gurtschlitz für Kabelbinder oder Klettband
EAR_X = 36.0
EAR_L = 26.0
EAR_W = 12.0
EAR_T = 4.0
EAR_SLOT_L = 16.0
EAR_SLOT_W = 4.5
EAR_SLOT_OFFSET = 6.5   # Schlitzmitte außerhalb der Wand

# Sicherungsöse durch Deckel und Boden, an einer Längsseite
LUG_L = 24.0
LUG_W = 11.0
LUG_SLOT_L = 16.0
LUG_SLOT_W = 5.0
LUG_SLOT_OFFSET = 5.5

# Platine: Auflage, Anschläge, zwei Klammern
PCB_STANDOFF = 5.0      # Platz für Lötstellen unter der Platine
PCB_PAD = 5.0           # Auflage unter jeder Ecke
PCB_FENCE = 2.0
PCB_X0 = -INNER_L / 2 + END_MARGIN
PCB_X1 = PCB_X0 + PCB_L + 2 * GAP
PCB_CX = (PCB_X0 + PCB_X1) / 2
PCB_Y = PCB_W / 2 + GAP
PCB_Z0 = FLOOR + PCB_STANDOFF
PCB_Z1 = PCB_Z0 + PCB_T
PCB_FENCE_Z = PCB_Z1 + 1.0
CLAMP_BOSS_Y = PCB_Y + 3.5
CLAMP_BOSS_R = 3.25
CLAMP_HOLE_D = 2.8      # Kernloch für eine M3-Schraube, die sich ihr Gewinde formt
CLAMP_L, CLAMP_W, CLAMP_T = 9.5, 8.0, 2.4

# Batteriehalter
BATT_X0 = PCB_X1 + DIVIDER
BATT_X1 = BATT_X0 + BATT_L + 2 * GAP
BATT_CX = (BATT_X0 + BATT_X1) / 2
BATT_Y = BATT_W / 2 + GAP
BATT_RIB_H = 6.0
BATT_HOLD_GAP = 0.6     # Luft zwischen Halter und Niederhalter im Deckel
BATT_HOLD_Y = 27.0      # Niederhalter liegen längs, außerhalb des Einschubwegs des Lesers

# Leser im Deckel
READER_X0 = -INNER_L / 2 + 8.5
READER_X1 = READER_X0 + READER_L
READER_GAP = 0.3
READER_PLAY = 0.15      # Luft zwischen Leser und Schräge der Schiene
RAIL_T = 1.6
RAIL_LIP = 1.2
RAIL_H = READER_T + READER_PLAY + RAIL_LIP
STAMP_X = (READER_X0 + READER_X1) / 2 - READER_ANTENNA_OFFSET

# Leuchtfenster: 5-mm-LED sitzt in einer Fassung unter einer dünnen Stelle.
# Die Fassung liegt neben dem Einschubweg des Lesers.
LED_X = -2.0
LED_Y = 27.0
LED_D = 5.2
LED_SKIN = 0.6

# Gravuren auf der Deckeloberseite
ENGRAVE = 0.4
PLATE_L, PLATE_W, PLATE_T = 50.0, 30.0, 1.2

# Stabhalter (eigenes Teil unter dem Boden)
HOLDER_T = 4.0
HOLDER_BAR_W = 14.0
HOLDER_SPINE_W = 24.0
HOLDER_TUBE_WALL = 3.2
HOLDER_DEPTH = 42.0
HOLDER_BOSS_H = 6.6
STAKE_FIT = 0.6

FONT_BOLD = Path("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf")

# Kunststoff für die Mengenangabe
PETG_DENSITY = 1.27     # g/cm³

_MIN = (Align.CENTER, Align.CENTER, Align.MIN)


# ---------------------------------------------------------------------------
# Hilfen
# ---------------------------------------------------------------------------

def box(x0, x1, y0, y1, z0, z1):
    x0, x1 = min(x0, x1), max(x0, x1)
    y0, y1 = min(y0, y1), max(y0, y1)
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=_MIN)


def cyl(x, y, r, z0, z1):
    return Pos(x, y, z0) * Cylinder(r, z1 - z0, align=_MIN)


def plate(length, width, radius, z0, z1, x=0.0, y=0.0):
    return Pos(x, y, z0) * extrude(RectangleRounded(length, width, radius), amount=z1 - z0)


def slot(length, width, z0, z1, x, y):
    return Pos(x, y, z0) * extrude(SlotOverall(length, width), amount=z1 - z0)


def outline(inset, z0, z1):
    """Grundriss des Gehäusekörpers, um `inset` nach innen versetzt."""
    return plate(OUTER_L - 2 * inset, OUTER_W - 2 * inset, CORNER_R - inset, z0, z1)


def union(shapes):
    result = shapes[0]
    for shape in shapes[1:]:
        result = result + shape
    return result


def corners():
    return [(sx, sy) for sx in (-1, 1) for sy in (-1, 1)]


def tower_y(sy):
    return sy * (OUTER_W / 2 + TOWER_OFFSET)


def tower(x, sy, z0, z1):
    """Schraubturm außen an der Längsseite, mit Steg zur Wand."""
    return cyl(x, tower_y(sy), TOWER_R, z0, z1) + box(
        x - TOWER_R, x + TOWER_R, sy * (OUTER_W / 2 - 1.0), tower_y(sy), z0, z1)


def lug_block(z0, z1):
    return plate(LUG_L, LUG_W + 2.0, 3.0, z0, z1, 0.0, OUTER_W / 2 + (LUG_W - 2.0) / 2)


def lug_slot(z0, z1):
    return slot(LUG_SLOT_L, LUG_SLOT_W, z0, z1, 0.0, OUTER_W / 2 + LUG_SLOT_OFFSET)


# ---------------------------------------------------------------------------
# Druckteile
# ---------------------------------------------------------------------------

def make_base():
    """Boden mit Wänden, Feder, Schraubtürmen, Gurtlaschen und Sicherungsöse."""
    body = outline(0.0, 0.0, SHOULDER_Z)
    body += outline(SKIRT_T + FIT, SHOULDER_Z - 1.0, TONGUE_Z)
    for sx, sy in corners():
        body += tower(sx * TOWER_X, sy, 0.0, SHOULDER_Z)
        body += plate(EAR_L, EAR_W + 2.0, 3.0, 0.0, EAR_T,
                      sx * EAR_X, sy * (OUTER_W / 2 + (EAR_W - 2.0) / 2))
    body += lug_block(0.0, SHOULDER_Z)

    # Innenraum
    body -= outline(WALL, FLOOR, TONGUE_Z + 1.0)

    # Platine: vier Eckklötze, aus denen die Platinentasche ausgeschnitten wird.
    # Übrig bleiben eine Auflage unter jeder Ecke und ein Anschlag außen herum.
    blocks = []
    for cx, ox in ((PCB_X0, -1), (PCB_X1, 1)):
        for cy, oy in ((-PCB_Y, -1), (PCB_Y, 1)):
            blocks.append(box(cx + ox * PCB_FENCE, cx - ox * PCB_PAD,
                              cy + oy * PCB_FENCE, cy - oy * PCB_PAD,
                              FLOOR - 0.5, PCB_FENCE_Z))
    inner = union(blocks)
    # Steg zwischen Platine und Batteriehalter
    inner += box(PCB_X1, BATT_X0, -INNER_W / 2 - 0.5, INNER_W / 2 + 0.5, FLOOR - 0.5, PCB_FENCE_Z)
    # Dome für die Platinenklammern mit Auflage unter der Platinenkante
    for sy in (-1, 1):
        inner += cyl(PCB_CX, sy * CLAMP_BOSS_Y, CLAMP_BOSS_R, FLOOR - 0.5, PCB_Z1)
        inner += box(PCB_CX - CLAMP_BOSS_R, PCB_CX + CLAMP_BOSS_R,
                     sy * CLAMP_BOSS_Y, sy * (INNER_W / 2 + 0.5), FLOOR - 0.5, PCB_Z1)
        inner += box(PCB_CX - 5.0, PCB_CX + 5.0,
                     sy * (PCB_Y - 3.0), sy * CLAMP_BOSS_Y, FLOOR - 0.5, PCB_Z0)
    inner -= box(PCB_X0, PCB_X1, -PCB_Y, PCB_Y, PCB_Z0, PCB_FENCE_Z + 5.0)

    # Batteriehalter: Rippen an den drei Wänden, die ihn mittig halten
    rib_top = FLOOR + BATT_RIB_H
    for y in (-15.0, 15.0):
        inner += box(BATT_X1, INNER_L / 2 + 0.5, y - 4.0, y + 4.0, FLOOR - 0.5, rib_top)
    for x in (BATT_X0 + 15.0, BATT_X1 - 15.0):
        for sy in (-1, 1):
            inner += box(x - 4.0, x + 4.0, sy * BATT_Y, sy * (INNER_W / 2 + 0.5),
                         FLOOR - 0.5, rib_top)
    body += inner

    # Bohrungen und Schlitze
    for sy in (-1, 1):
        # Kernloch der Platinenklammer, unten geschlossen
        body -= cyl(PCB_CX, sy * CLAMP_BOSS_Y, CLAMP_HOLE_D / 2, PCB_Z1 - 6.0, PCB_Z1 + 1.0)
    for sx, sy in corners():
        x, y = sx * TOWER_X, tower_y(sy)
        body -= cyl(x, y, SCREW_D / 2, NUT_Z - 7.0, SHOULDER_Z + 1.0)
        # Mutterntasche, von außen seitlich zu bestücken
        body -= box(x - NUT_AF / 2, x + NUT_AF / 2,
                    y - sy * 3.4, y + sy * (TOWER_R + 1.0), NUT_Z, NUT_Z + NUT_H)
        body -= slot(EAR_SLOT_L, EAR_SLOT_W, -1.0, EAR_T + 1.0,
                     sx * EAR_X, sy * (OUTER_W / 2 + EAR_SLOT_OFFSET))
    body -= lug_slot(-1.0, SHOULDER_Z + 1.0)
    return body


def make_lid():
    """Deckel mit Nut für Feder und Dichtschnur, Leserschienen und Niederhaltern."""
    lid = outline(0.0, LID_BOTTOM_Z, TOTAL_H)
    for sx, sy in corners():
        lid += tower(sx * TOWER_X, sy, LID_BOTTOM_Z, TOTAL_H)
    lid += lug_block(LID_BOTTOM_Z, TOTAL_H)

    # Nut für die Feder des Bodens, am Grund liegt die Dichtschnur
    lid -= outline(SKIRT_T, LID_BOTTOM_Z - 1.0, GROOVE_Z) - outline(
        WALL + FIT, LID_BOTTOM_Z - 2.0, GROOVE_Z + 1.0)
    # Innenraum und gekürzte Innenlippe
    lid -= outline(RIM_T, LID_BOTTOM_Z - 1.0, LID_INNER_Z)
    lid -= outline(WALL + FIT, LID_BOTTOM_Z - 1.0, LIP_BOTTOM_Z)

    # Leser: zwei Schienen mit schräger Nase, Anschlag am äußeren Ende. Der
    # Leser wird von der Gehäusemitte her eingeschoben, Rückseite zum Deckel.
    rail_z = LID_INNER_Z - RAIL_H
    y_in = READER_W / 2 + READER_GAP
    # Die Nase wächst mit 45 Grad, damit sie ohne Stütze druckbar ist.
    nose = Polygon(
        (y_in + 0.5, LID_INNER_Z - READER_T - READER_PLAY),
        (y_in, LID_INNER_Z - READER_T - READER_PLAY),
        (y_in - RAIL_LIP, rail_z),
        (y_in + 0.5, rail_z),
        align=None,
    )
    rail = box(READER_X0 - READER_GAP, READER_X1, y_in, y_in + RAIL_T, rail_z, LID_INNER_Z + 0.5)
    rail += Pos(READER_X0 - READER_GAP, 0.0, 0.0) * extrude(
        Plane.YZ * nose, amount=READER_L + READER_GAP)
    lid += rail
    lid += rail.mirror(Plane.XZ)
    lid += box(READER_X0 - READER_GAP - RAIL_T, READER_X0 - READER_GAP, -15.0, 15.0,
               LID_INNER_Z - 3.0, LID_INNER_Z + 0.5)

    # Fassung für eine 5-mm-LED
    lid += cyl(LED_X, LED_Y, LED_D / 2 + 1.6, LID_INNER_Z - 5.0, LID_INNER_Z + 0.5)
    # Niederhalter für den Batteriehalter, zwei Rippen längs über seinen Rändern
    for sy in (-1, 1):
        lid += box(BATT_CX - 24.0, BATT_CX + 24.0, sy * (BATT_HOLD_Y - 1.0),
                   sy * (BATT_HOLD_Y + 1.0), FLOOR + BATT_H + BATT_HOLD_GAP, LID_INNER_Z + 0.5)

    # Leuchtfenster: Die LED sitzt unter einer dünnen Stelle der Deckelplatte.
    lid -= cyl(LED_X, LED_Y, LED_D / 2, LID_INNER_Z - 6.0, TOTAL_H - LED_SKIN)
    # Schrauben mit versenktem Kopf
    for sx, sy in corners():
        x, y = sx * TOWER_X, tower_y(sy)
        lid -= cyl(x, y, SCREW_D / 2, LID_BOTTOM_Z - 1.0, TOTAL_H + 1.0)
        lid -= cyl(x, y, SCREW_HEAD_D / 2, TOTAL_H - SCREW_HEAD_H, TOTAL_H + 1.0)
    lid -= lug_slot(LID_BOTTOM_Z - 1.0, TOTAL_H + 1.0)

    # Gravuren auf der Oberseite: Stempelfeld über der Antenne, Rahmen für das
    # Nummernschild. Schmale Linien, weil die Oberseite beim Druck unten liegt.
    z0, z1 = TOTAL_H - ENGRAVE, TOTAL_H + 1.0
    for r_out, r_in in ((20.0, 18.8), (11.0, 9.8)):
        lid -= cyl(STAMP_X, 0.0, r_out, z0, z1) - cyl(STAMP_X, 0.0, r_in, z0 - 1.0, z1 + 1.0)
    lid -= cyl(STAMP_X, 0.0, 1.5, z0, z1)
    lid -= plate(PLATE_L + 4.0, PLATE_W + 4.0, 4.0, z0, z1, BATT_CX, 0.0) - plate(
        PLATE_L + 2.0, PLATE_W + 2.0, 3.0, z0 - 1.0, z1 + 1.0, BATT_CX, 0.0)
    return lid


def make_pcb_clamp():
    """Klammer, die die Platinenkante niederhält. Zwei Stück je Station."""
    clamp = plate(CLAMP_W, CLAMP_L, 1.5, 0.0, CLAMP_T)
    # Das Loch sitzt außermittig über dem Dom, die Klammer greift 3 mm auf die Platine.
    return clamp - cyl(0.0, CLAMP_L / 2 - CLAMP_BOSS_R, SCREW_D / 2, -1.0, CLAMP_T + 1.0)


def make_number_plate(number="31"):
    """Nummernschild zum Aufkleben, Ziffern erhaben für einen Farbwechsel."""
    base = plate(PLATE_L, PLATE_W, 2.5, 0.0, PLATE_T)
    font = {"font_path": str(FONT_BOLD)} if FONT_BOLD.exists() else {}
    digits = Text(str(number), font_size=21.0, font_style=FontStyle.BOLD, **font)
    return base + Pos(0.0, 0.0, PLATE_T - 0.1) * extrude(digits, amount=0.9)


def make_stake_holder():
    """Stabhalter in Drucklage: Rahmen auf dem Bett, Rohr nach oben.

    Im Einsatz sitzt er umgedreht unter dem Boden und wird mit vier Schrauben
    M3 × 12 durch die Gurtschlitze der Laschen verschraubt.
    """
    tube_r = STAKE_D / 2 + STAKE_FIT / 2 + HOLDER_TUBE_WALL
    top = HOLDER_T + HOLDER_DEPTH
    y_hole = OUTER_W / 2 + EAR_SLOT_OFFSET
    bar_l = 2 * (OUTER_W / 2 + EAR_W)

    holder = plate(2 * EAR_X, HOLDER_SPINE_W, 3.0, 0.0, HOLDER_T)
    for sx in (-1, 1):
        holder += plate(HOLDER_BAR_W, bar_l, 4.0, 0.0, HOLDER_T, sx * EAR_X, 0.0)
        for sy in (-1, 1):
            holder += cyl(sx * EAR_X, sy * y_hole, 5.5, 0.0, HOLDER_BOSS_H)
    holder += cyl(0.0, 0.0, tube_r, 0.0, top)
    # Fahne mit Öse für die Schnur des Postenschirms
    holder += box(tube_r - 1.0, tube_r + 13.0, -2.0, 2.0, 0.0, 22.0)

    holder -= cyl(0.0, 0.0, STAKE_D / 2 + STAKE_FIT / 2, HOLDER_T, top + 1.0)
    for sx, sy in corners():
        x, y = sx * EAR_X, sy * y_hole
        holder -= cyl(x, y, SCREW_D / 2, -1.0, HOLDER_BOSS_H + 1.0)
        holder -= Pos(x, y, HOLDER_BOSS_H - NUT_H + 0.2) * extrude(
            RegularPolygon(radius=NUT_AF / 2, side_count=6, major_radius=False), amount=NUT_H)
    # Querloch für eine Holzschraube, die den Stab sichert
    holder -= Pos(0.0, 0.0, HOLDER_T + 26.0) * Rot(90.0, 0.0, 0.0) * Cylinder(
        SCREW_D / 2, 2 * tube_r + 2.0)
    holder -= Pos(tube_r + 7.0, 0.0, 14.0) * Rot(90.0, 0.0, 0.0) * Cylinder(3.0, 10.0)
    return holder


# ---------------------------------------------------------------------------
# Lage der Teile
# ---------------------------------------------------------------------------

def lid_for_printing(lid):
    """Deckel mit der Oberseite auf dem Druckbett."""
    return Pos(0.0, 0.0, TOTAL_H) * Rot(180.0, 0.0, 0.0) * lid


def stake_holder_in_assembly(holder):
    """Stabhalter unter dem Boden, Rohr nach unten."""
    return Rot(180.0, 0.0, 0.0) * holder


def clamps_in_assembly(clamp):
    """Beide Klammern auf ihren Domen, die lange Seite greift auf die Platine."""
    offset = CLAMP_L / 2 - CLAMP_BOSS_R
    return [
        Pos(PCB_CX, CLAMP_BOSS_Y - offset, PCB_Z1) * clamp,
        Pos(PCB_CX, -CLAMP_BOSS_Y + offset, PCB_Z1) * Rot(0.0, 0.0, 180.0) * clamp,
    ]


def number_plate_in_assembly(number_plate):
    return Pos(BATT_CX, 0.0, TOTAL_H) * number_plate


# ---------------------------------------------------------------------------
# Platzhalter der Bauteile, für Kollisionsprüfung und Bilder
# ---------------------------------------------------------------------------

def make_seal():
    """Dichtschnur, gepresst zwischen Feder und Nutgrund."""
    return outline(SKIRT_T + 0.45, TONGUE_Z, TONGUE_Z + SEAL_SPACE - LID_GAP) - outline(
        WALL + FIT - 0.45, TONGUE_Z - 1.0, TONGUE_Z + SEAL_SPACE)


def make_pcb_board():
    return box(PCB_X0 + GAP, PCB_X1 - GAP, -PCB_W / 2, PCB_W / 2, PCB_Z0, PCB_Z1)


def make_pcb_envelope():
    """Raum, den die Bauteile auf der Platine höchstens belegen."""
    return box(PCB_X0 + GAP + 3.0, PCB_X1 - GAP - 3.0, -PCB_W / 2 + 3.0, PCB_W / 2 - 3.0,
               PCB_Z1, PCB_Z1 + PCB_STACK)


def make_pcb_parts():
    """Grobe Bauteile auf der Platine, nur für die Bilder. Die Anordnung ist frei gewählt."""
    z = PCB_Z1
    socket_h = 8.5
    parts = {}
    # XIAO auf zwei Buchsenleisten, USB zum Gehäuseende
    xiao_x = PCB_X0 + GAP + 14.0
    parts["buchsen"] = union([
        box(xiao_x - 9.0, xiao_x + 9.0, sy * 7.62 - 1.25, sy * 7.62 + 1.25, z, z + socket_h)
        for sy in (-1, 1)])
    parts["xiao"] = box(xiao_x - 10.5, xiao_x + 10.5, -8.9, 8.9, z + socket_h + 2.5,
                        z + socket_h + 3.7)
    parts["xiao_metall"] = box(xiao_x - 10.5, xiao_x - 3.2, -4.5, 4.5, z + socket_h + 3.7,
                               z + socket_h + 6.9) + box(
        xiao_x + 0.5, xiao_x + 9.5, -6.0, 6.0, z + socket_h + 3.7, z + socket_h + 5.9)
    # Uhrmodul steht auf einer Stiftleiste
    rtc_x = PCB_X0 + GAP + 44.0
    parts["uhr"] = box(rtc_x - 7.5, rtc_x + 7.5, 10.0, 12.0, z + 2.5, z + 16.5) + box(
        rtc_x - 6.5, rtc_x + 6.5, 12.0, 14.5, z, z + 8.5)
    parts["uhr_zelle"] = Pos(rtc_x, 10.0, z + 10.5) * Rot(90.0, 0.0, 0.0) * Cylinder(4.8, 2.6)
    # Summer
    buzzer_x = PCB_X0 + GAP + 66.0
    parts["summer"] = cyl(buzzer_x, -10.0, 6.0, z, z + 8.5)
    return parts


def make_battery_holder():
    return box(BATT_X0 + GAP, BATT_X1 - GAP, -BATT_W / 2, BATT_W / 2, FLOOR, FLOOR + BATT_H)


def reader_z():
    """Unter- und Oberkante der Leserplatine. Die Rückseite liegt am Deckel an."""
    return LID_INNER_Z - READER_T, LID_INNER_Z


def make_reader_board():
    z0, z1 = reader_z()
    return box(READER_X0, READER_X1, -READER_W / 2, READER_W / 2, z0, z1)


def make_reader_envelope():
    """Raum für Bauteile und Lötstellen unter dem Leser."""
    z0, _ = reader_z()
    return box(READER_X0 + 2.0, READER_X1 - 2.0, -READER_W / 2 + 2.5, READER_W / 2 - 2.5,
               z0 - READER_PARTS, z0)


def make_reader_path():
    """Raum, den der Leser samt Bauteilen beim Einschieben in die Schienen überstreicht."""
    z0, z1 = reader_z()
    board = box(READER_X0, READER_X1 + READER_L, -READER_W / 2, READER_W / 2, z0, z1)
    parts = box(READER_X0 + 2.0, READER_X1 + READER_L, -READER_W / 2 + 2.5,
                READER_W / 2 - 2.5, z0 - READER_PARTS, z0)
    return board + parts


def make_screws():
    """Vier Deckelschrauben M3 × 16 mit Zylinderkopf."""
    parts = []
    for sx, sy in corners():
        x, y = sx * TOWER_X, tower_y(sy)
        seat = TOTAL_H - SCREW_HEAD_H
        parts.append(cyl(x, y, 2.75, seat, seat + 3.0) + cyl(x, y, 1.5, seat - SCREW_L, seat))
    return union(parts)


def make_nuts():
    parts = []
    for sx, sy in corners():
        # Die Mutter liegt mit zwei Flächen an den Seiten der Tasche.
        parts.append(Pos(sx * TOWER_X, tower_y(sy), NUT_Z + 0.2) * Rot(0.0, 0.0, 30.0) * (extrude(
            RegularPolygon(radius=5.5 / 2, side_count=6, major_radius=False), amount=2.4)
            - cyl(0.0, 0.0, 1.5, -1.0, 4.0)))
    return union(parts)


def make_stake(length=260.0):
    return cyl(0.0, 0.0, STAKE_D / 2, -HOLDER_T - HOLDER_DEPTH - length + 4.0, -HOLDER_T - 0.5)


def seal_length():
    """Länge der Dichtschnur auf der Mittellinie der Feder."""
    inset = SKIRT_T + FIT + (WALL - SKIRT_T - FIT) / 2
    radius = CORNER_R - inset
    straight = 2 * (OUTER_L - 2 * inset - 2 * radius) + 2 * (OUTER_W - 2 * inset - 2 * radius)
    return straight + 2 * 3.141592653589793 * radius
