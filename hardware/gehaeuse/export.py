"""Postenfuchs – Druckdateien, Prüfbericht und Teile für die Bilder

SPDX-License-Identifier: CERN-OHL-S-2.0

Aufruf im Ordner hardware/gehaeuse:

    ../.venv/bin/python export.py                 # Druckdateien und Prüfbericht
    ../.venv/bin/python export.py --bilder DIR    # zusätzlich Teile für bilder.py

Die Prüfung ersetzt keinen Probedruck. Sie zeigt nur, ob die Teile in sich
stimmig sind: gültige Körper, keine Durchdringungen in der Baugruppe, Platz auf
dem Druckbett, Überhänge in Drucklage.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

import numpy as np
from build123d import export_step, export_stl

import station as s

HERE = Path(__file__).resolve().parent
BED = (180.0, 180.0, 180.0)        # kleinstes verbreitetes Druckbett
OVERHANG_LIMIT_DEG = 45.0


# ---------------------------------------------------------------------------
# Prüfungen
# ---------------------------------------------------------------------------

def volume_of(shape):
    return float(getattr(shape, "volume", 0.0) or 0.0)


def overlap(a, b):
    """Volumen, in dem sich zwei Körper durchdringen."""
    return volume_of(a & b)


def triangles(shape):
    vertices, faces = shape.tessellate(0.02, 0.2)
    points = np.array([(v.X, v.Y, v.Z) for v in vertices])
    return points, np.array(faces, dtype=int)


def overhangs(shape):
    """Flächen in Drucklage, die flacher als 45 Grad nach unten zeigen.

    Liefert zusammenhängende Flächen mit Höhe, Größe und Ausdehnung. Flächen
    auf dem Druckbett zählen nicht.
    """
    points, faces = triangles(shape)
    a, b, c = points[faces[:, 0]], points[faces[:, 1]], points[faces[:, 2]]
    normal = np.cross(b - a, c - a)
    area = np.linalg.norm(normal, axis=1) / 2
    unit_z = np.divide(normal[:, 2], 2 * area, out=np.zeros_like(area), where=area > 1e-12)
    lowest = np.minimum(np.minimum(a[:, 2], b[:, 2]), c[:, 2])
    limit = -math.cos(math.radians(OVERHANG_LIMIT_DEG)) - 1e-6
    selected = np.where((unit_z < limit) & (lowest > 0.01) & (area > 1e-9))[0]

    # Dreiecke über gemeinsame Ecken zu Flächen verbinden
    parent = {int(i): int(i) for i in selected}

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    by_vertex = defaultdict(list)
    for i in selected:
        for vertex in faces[i]:
            by_vertex[tuple(np.round(points[vertex], 3))].append(int(i))
    for group in by_vertex.values():
        for other in group[1:]:
            parent[find(other)] = find(group[0])

    patches = defaultdict(list)
    for i in selected:
        patches[find(int(i))].append(int(i))
    result = []
    for members in patches.values():
        corner_points = np.concatenate([a[members], b[members], c[members]])
        patch_area = float(area[members].sum())
        # Umfang: Kanten, die nur zu einem Dreieck der Fläche gehören
        edge_count = defaultdict(int)
        for i in members:
            keys = [tuple(np.round(points[v], 3)) for v in faces[i]]
            for k in range(3):
                edge_count[tuple(sorted((keys[k], keys[(k + 1) % 3])))] += 1
        perimeter = sum(math.dist(p, q) for (p, q), n in edge_count.items() if n == 1)
        size = corner_points.max(axis=0) - corner_points.min(axis=0)
        short, long = float(min(size[0], size[1])), float(max(size[0], size[1]))
        if patch_area < 0.5 * short * long:
            # Ring, Rahmen oder Linie: Der Drucker überbrückt nur die Linienbreite.
            # Sie ist die schmale Seite eines Rechtecks mit gleicher Fläche und
            # gleichem Umfang.
            root = math.sqrt(max(perimeter ** 2 - 16 * patch_area, 0.0))
            short, long = (perimeter - root) / 4, (perimeter + root) / 4
        result.append({
            "z": float(corner_points[:, 2].min()),
            "area": patch_area,
            "span": short,
            "length": long,
            "flat": bool(np.all(unit_z[members] < -0.999)),
        })
    return sorted(result, key=lambda p: (-p["area"]))


def summarize_overhangs(patches):
    """Fasst gleichartige Flächen zusammen: (Höhe, Spannweite) → Anzahl."""
    groups = defaultdict(lambda: {"count": 0, "area": 0.0, "length": 0.0, "flat": True})
    for p in patches:
        if p["area"] < 0.05:
            continue
        key = (round(p["z"], 1), round(p["span"], 1))
        g = groups[key]
        g["count"] += 1
        g["area"] += p["area"]
        g["length"] = max(g["length"], p["length"])
        g["flat"] = g["flat"] and p["flat"]
    return sorted(groups.items())


# ---------------------------------------------------------------------------
# Teile
# ---------------------------------------------------------------------------

def build():
    base = s.make_base()
    lid = s.make_lid()
    clamp = s.make_pcb_clamp()
    plate = s.make_number_plate("31")
    holder = s.make_stake_holder()

    # Druckteile in Drucklage
    printed = {
        "boden": base,
        "deckel": s.lid_for_printing(lid),
        "platinenklammer": clamp,
        "nummernschild-31": plate,
        "stabhalter": holder,
    }
    # Baugruppe: Name → (Körper, Werkstoff für die Bilder, Gruppe)
    clamps = s.clamps_in_assembly(clamp)
    assembly = {
        "boden": (base, "gehaeuse_weiss", "boden"),
        "deckel": (lid, "gehaeuse_orange", "deckel"),
        "nummernschild": (s.number_plate_in_assembly(s.plate(
            s.PLATE_L, s.PLATE_W, 2.5, 0.0, s.PLATE_T)), "schwarz", "deckel"),
        "ziffern": (s.number_plate_in_assembly(plate) - s.number_plate_in_assembly(s.plate(
            s.PLATE_L + 2.0, s.PLATE_W + 2.0, 2.5, -1.0, s.PLATE_T)), "weiss", "deckel"),
        "dichtung": (s.make_seal(), "gummi", "dichtung"),
        "klammern": (clamps[0] + clamps[1], "gehaeuse_grau", "platine"),
        "platine": (s.make_pcb_board(), "platine_schwarz", "platine"),
        "batteriehalter": (s.make_battery_holder(), "schwarz", "batterie"),
        "leser": (s.make_reader_board(), "platine_blau", "leser"),
        "schrauben": (s.make_screws(), "stahl", "schrauben"),
        "muttern": (s.make_nuts(), "stahl", "boden"),
        "stabhalter": (s.stake_holder_in_assembly(holder), "gehaeuse_grau", "stabhalter"),
        "stab": (s.make_stake(), "holz", "stab"),
    }
    part_materials = {"buchsen": "schwarz", "xiao": "platine_schwarz", "xiao_metall": "stahl",
                      "uhr": "platine_blau", "uhr_zelle": "stahl", "summer": "schwarz"}
    for name, shape in s.make_pcb_parts().items():
        assembly[name] = (shape, part_materials[name], "platine")
    return printed, assembly


def check(printed, assembly):
    lines, problems = [], []

    def note(text):
        lines.append(text)

    def fail(text):
        problems.append(text)
        lines.append(f"**Fehler:** {text}")

    note("## Druckteile\n")
    note("| Teil | Größe in Drucklage (mm) | Volumen (cm³) | PETG massiv (g) | Körper gültig |")
    note("| --- | --- | --- | --- | --- |")
    for name, shape in printed.items():
        size = shape.bounding_box().size
        low = shape.bounding_box().min.Z
        volume = volume_of(shape) / 1000
        valid = bool(shape.is_valid) if not callable(shape.is_valid) else bool(shape.is_valid())
        solids = len(shape.solids())
        note(f"| `{name}` | {size.X:.1f} × {size.Y:.1f} × {size.Z:.1f} | {volume:.1f} | "
             f"{volume * s.PETG_DENSITY:.0f} | {'ja' if valid else 'nein'} |")
        if not valid:
            fail(f"{name}: Körper ist ungültig.")
        if solids != 1:
            fail(f"{name}: besteht aus {solids} getrennten Körpern.")
        if abs(low) > 1e-6:
            fail(f"{name}: liegt nicht auf dem Druckbett (z = {low:.3f}).")
        if size.X > BED[0] or size.Y > BED[1] or size.Z > BED[2]:
            fail(f"{name}: passt nicht auf ein Bett von {BED[0]:.0f} × {BED[1]:.0f} mm.")
    note("")
    note("Die Gramm-Angabe gilt für massiven Druck und ist damit eine Obergrenze.")
    note("")

    note("## Durchdringungen in der Baugruppe\n")
    base, lid = assembly["boden"][0], assembly["deckel"][0]
    pairs = [
        ("Boden", base, "Deckel", lid),
        ("Boden", base, "Platine", assembly["platine"][0]),
        ("Boden", base, "Bauteile auf der Platine (Hüllraum)", s.make_pcb_envelope()),
        ("Boden", base, "Batteriehalter", assembly["batteriehalter"][0]),
        ("Boden", base, "Platinenklammern", assembly["klammern"][0]),
        ("Boden", base, "Stabhalter", assembly["stabhalter"][0]),
        ("Boden", base, "Schrauben", assembly["schrauben"][0]),
        ("Boden", base, "Muttern", assembly["muttern"][0]),
        ("Boden", base, "Dichtschnur", assembly["dichtung"][0]),
        ("Deckel", lid, "Leser", assembly["leser"][0]),
        ("Deckel", lid, "Bauteile unter dem Leser (Hüllraum)", s.make_reader_envelope()),
        ("Deckel", lid, "Einschubweg des Lesers", s.make_reader_path()),
        ("Deckel", lid, "Bauteile auf der Platine (Hüllraum)", s.make_pcb_envelope()),
        ("Deckel", lid, "Batteriehalter", assembly["batteriehalter"][0]),
        ("Deckel", lid, "Schrauben", assembly["schrauben"][0]),
        ("Deckel", lid, "Dichtschnur", assembly["dichtung"][0]),
        ("Platinenklammern", assembly["klammern"][0], "Platine", assembly["platine"][0]),
        ("Bauteile unter dem Leser (Hüllraum)", s.make_reader_envelope(),
         "Bauteile auf der Platine (Hüllraum)", s.make_pcb_envelope()),
    ]
    note("| Teil A | Teil B | gemeinsames Volumen (mm³) |")
    note("| --- | --- | --- |")
    for name_a, a, name_b, b in pairs:
        common = overlap(a, b)
        note(f"| {name_a} | {name_b} | {common:.2f} |")
        if common > 0.01:
            fail(f"{name_a} und {name_b} durchdringen sich ({common:.2f} mm³).")
    note("")

    note("## Höhen im Innenraum\n")
    reader_low = s.reader_z()[0] - s.READER_PARTS
    pcb_high = s.PCB_Z1 + s.PCB_STACK
    battery_top = s.FLOOR + s.BATT_H
    screw_tip = s.TOTAL_H - s.SCREW_HEAD_H - s.SCREW_L
    note(f"- Oberkante der Bauteile auf der Platine: z = {pcb_high:.1f}")
    note(f"- Unterkante der Bauteile am Leser: z = {reader_low:.1f}, Luft dazwischen "
         f"{reader_low - pcb_high:.1f} mm")
    note(f"- Oberkante Batteriehalter: z = {battery_top:.1f}, Niederhalter im Deckel ab "
         f"z = {battery_top + s.BATT_HOLD_GAP:.1f}")
    note(f"- Deckelschraube M3 × {s.SCREW_L:.0f}: Spitze bei z = {screw_tip:.1f}, Mutter von "
         f"z = {s.NUT_Z:.1f} bis {s.NUT_Z + 2.4:.1f}")
    note(f"- Dichtschnur {s.SEAL_D:.0f} mm: {s.seal_length():.0f} mm je Station, gepresst auf "
         f"{s.SEAL_SPACE - s.LID_GAP:.1f} bis {s.SEAL_SPACE:.1f} mm")
    if reader_low - pcb_high < 2.0:
        fail("Zu wenig Luft zwischen Platine und Leser.")
    if screw_tip > s.NUT_Z:
        fail("Die Deckelschraube erreicht die Mutter nicht.")
    note("")

    note("## Überhänge in Drucklage\n")
    note(f"Flächen, die flacher als {OVERHANG_LIMIT_DEG:.0f} Grad nach unten zeigen und nicht "
         "auf dem Bett liegen. „Spannweite“ ist die kürzere Seite der Fläche, über die der "
         "Drucker eine Brücke legen muss. Bei Ringen und Rahmen ist es die Breite der Linie.\n")
    note("| Teil | Höhe z (mm) | Anzahl | Spannweite (mm) | Länge (mm) | Art |")
    note("| --- | --- | --- | --- | --- | --- |")
    widest = 0.0
    for name, shape in printed.items():
        groups = summarize_overhangs(overhangs(shape))
        if not groups:
            note(f"| `{name}` | – | 0 | – | – | keine |")
        for (z, span), g in groups:
            kind = "ebene Decke" if g["flat"] else "Rundung oder Schräge"
            note(f"| `{name}` | {z:.1f} | {g['count']} | {span:.1f} | {g['length']:.1f} | {kind} |")
            if g["flat"]:
                widest = max(widest, span)
    note("")
    note(f"Größte Spannweite einer ebenen Decke: {widest:.1f} mm.")
    if widest > 10.0:
        fail(f"Eine Decke mit {widest:.1f} mm Spannweite braucht vermutlich Stützen.")
    note("")
    return lines, problems


def write_report(lines, problems, path):
    head = [
        f"# Prüfbericht zum Gehäuse, Entwurf v{s.VERSION}",
        "",
        f"Erzeugt am {date.today().strftime('%d.%m.%Y')} von `export.py`. Der Bericht prüft nur "
        "die Geometrie. Die Maße der Bauteile sind Annahmen, gedruckt und zusammengebaut ist "
        "noch nichts.",
        "",
        f"Außenmaße des Gehäusekörpers: {s.OUTER_L:.1f} × {s.OUTER_W:.1f} × {s.TOTAL_H:.1f} mm, "
        f"Innenraum {s.INNER_L:.1f} × {s.INNER_W:.1f} mm.",
        "",
        f"**Ergebnis:** {'keine Fehler gefunden' if not problems else f'{len(problems)} Fehler'}.",
        "",
    ]
    path.write_text("\n".join(head + lines), encoding="utf-8")


# ---------------------------------------------------------------------------
# Ausgabe
# ---------------------------------------------------------------------------

def export_print_files(printed):
    stl_dir, step_dir = HERE / "druck", HERE / "cad"
    stl_dir.mkdir(exist_ok=True)
    step_dir.mkdir(exist_ok=True)
    for name, shape in printed.items():
        export_stl(shape, str(stl_dir / f"{name}.stl"), tolerance=0.01, angular_tolerance=0.15)
        export_step(shape, str(step_dir / f"{name}.step"), timestamp="2026-11-29T00:00:00")


def export_render_parts(assembly, target):
    target.mkdir(parents=True, exist_ok=True)
    manifest = []
    for name, (shape, material, group) in assembly.items():
        export_stl(shape, str(target / f"{name}.stl"), tolerance=0.01, angular_tolerance=0.1)
        manifest.append({"name": name, "file": f"{name}.stl", "material": material,
                         "group": group})
    # Ankerpunkte für die Beschriftung: Name → (Punkt in der Baugruppe, Gruppe)
    side = -s.OUTER_W / 2
    anchors = {
        "stempelfeld": ([s.STAMP_X + 13.0, -13.0, s.TOTAL_H], "deckel"),
        "leuchtfenster": ([s.LED_X, s.LED_Y, s.TOTAL_H], "deckel"),
        "nummer": ([s.BATT_CX + 14.0, -6.0, s.TOTAL_H + s.PLATE_T], "deckel"),
        "schraube": ([s.TOWER_X, side - s.TOWER_OFFSET, s.TOTAL_H - 2.0], "deckel"),
        "deckel": ([s.OUTER_L / 2 - 6.0, side + 10.0, s.TOTAL_H], "deckel"),
        "lasche": ([-s.EAR_X + 9.0, side - s.EAR_SLOT_OFFSET - 3.5, s.EAR_T], "boden"),
        "oese": ([8.0, -side + s.LUG_W - 2.0, s.TOTAL_H], "deckel"),
        "mutter": ([-s.TOWER_X, side - s.TOWER_OFFSET - s.TOWER_R, s.NUT_Z + 1.4], "boden"),
        "boden": ([s.OUTER_L / 2 - 4.0, side, 12.0], "boden"),
        "feder": ([s.OUTER_L / 2 - 2.4, 14.0, s.TONGUE_Z], "boden"),
        "platine": ([s.PCB_X1 - 14.0, -s.PCB_W / 2 + 7.0, s.PCB_Z1], "platine"),
        "xiao": ([s.PCB_X0 + 16.0, -4.0, s.PCB_Z1 + 15.0], "platine"),
        "uhr": ([s.PCB_X0 + 46.0, 11.0, s.PCB_Z1 + 16.5], "platine"),
        "klammer": ([s.PCB_CX - 2.0, s.CLAMP_BOSS_Y - 1.0, s.PCB_Z1 + s.CLAMP_T], "platine"),
        "batterie": ([s.BATT_CX + 22.0, 14.0, s.FLOOR + s.BATT_H], "batterie"),
        "dichtung": ([-s.OUTER_L / 2 + 2.4, -10.0, s.TONGUE_Z + 1.0], "dichtung"),
        "leser": ([(s.READER_X0 + s.READER_X1) / 2 - 8.0, 4.0, s.reader_z()[0]], "leser"),
        "schiene": ([s.READER_X1 - 10.0, -s.READER_W / 2 - 1.0, s.LID_INNER_Z - s.RAIL_H],
                    "deckel"),
        "niederhalter": ([s.BATT_CX + 10.0, s.BATT_HOLD_Y,
                          s.FLOOR + s.BATT_H + s.BATT_HOLD_GAP], "deckel"),
        "led": ([s.LED_X, s.LED_Y - 4.0, s.LID_INNER_Z - 5.0], "deckel"),
        "nut": ([s.OUTER_L / 2 - 2.4, -14.0, s.LID_BOTTOM_Z], "deckel"),
        "schrauben": ([s.TOWER_X, side - s.TOWER_OFFSET, s.TOTAL_H], "schrauben"),
        "stabhalter": ([-4.0, -(s.STAKE_D / 2 + 3.5), -s.HOLDER_T - 24.0], "stabhalter"),
        "schirmoese": ([s.STAKE_D / 2 + 10.5, -2.0, -14.0], "stabhalter"),
        "rahmen": ([s.EAR_X, side - 6.0, -s.HOLDER_T], "stabhalter"),
        "stab": ([0.0, -s.STAKE_D / 2, -s.HOLDER_T - s.HOLDER_DEPTH - 40.0], "stab"),
    }
    anchors = {name: {"point": point, "group": group} for name, (point, group) in anchors.items()}
    data = {"version": s.VERSION, "parts": manifest, "anchors": anchors,
            "size": [s.OUTER_L, s.OUTER_W, s.TOTAL_H]}
    (target / "manifest.json").write_text(json.dumps(data, indent=1), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--bilder", type=Path, help="Ordner für die Teile der Bilder")
    parser.add_argument("--nur-pruefen", action="store_true", help="keine Dateien schreiben")
    args = parser.parse_args()

    printed, assembly = build()
    lines, problems = check(printed, assembly)
    print("\n".join(lines))
    if not args.nur_pruefen:
        export_print_files(printed)
        write_report(lines, problems, HERE / "pruefbericht.md")
        if args.bilder:
            export_render_parts(assembly, args.bilder)
    if problems:
        print(f"\n{len(problems)} Fehler:", *problems, sep="\n- ", file=sys.stderr)
        return 1
    print("\nKeine Fehler gefunden.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
