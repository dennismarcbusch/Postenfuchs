# Postenfuchs – Konzeptstudie der Station als Blender-Szene
# SPDX-License-Identifier: CERN-OHL-S-2.0
#
# KEINE Konstruktion. Die Szene zeigt nur, wie die Station aussehen könnte.
# Gehäuseform und Befestigung sind offen (Punkt 13 in docs/offene-punkte.md).
# Die Maße der Bauteile stammen aus docs/hardware.md und docs/recherche.md,
# die Maße des Gehäuses sind geschätzt.
#
# Aufruf:
#   blender -b -P station_konzept.py -- <ansicht> <ausgabe.png> [samples] [skalierung]
#   ansicht: "hero" (geschlossen, nah), "posten" (am Postenständer mit Schirm)
#            oder "offen" (aufgeklappt, mit Ankerpunkten für die Beschriftung)
#
# Alle Maße in Millimetern. Die Szene hängt an einem Leerobjekt mit Maßstab 0,001.

import json
import math
import sys

import bmesh
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
VIEW = argv[0] if len(argv) > 0 else "hero"
OUT = argv[1] if len(argv) > 1 else "/tmp/station.png"
SAMPLES = int(argv[2]) if len(argv) > 2 else 96
RES_SCALE = float(argv[3]) if len(argv) > 3 else 1.0

FONT_BOLD = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"

# --- Maße des Gehäuses (geschätzt) ---------------------------------------
L, W, R = 170.0, 80.0, 12.0      # Länge, Breite, Eckradius
T = 3.0                          # Wandstärke
HB, HL, GAP = 30.0, 10.0, 0.8    # Höhe Boden, Höhe Deckel, Dichtungsfuge
XS = -40.0                       # Mitte des Stempelfelds in x
LUG_X0, LUG_X1, LUG_W = L / 2 - 2.5, L / 2 + 22.0, 34.0   # Öse
SLOT_X = L / 2 + 11.0
SCREWS = [(sx * 76.5, sy * 31.5) for sx in (-1, 1) for sy in (-1, 1)]

# --- Szene leeren --------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
coll = scene.collection

root = bpy.data.objects.new("root", None)
root.scale = (0.001, 0.001, 0.001)
coll.objects.link(root)


def link(o, parent):
    coll.objects.link(o)
    o.parent = parent
    return o


# --- Materialien ---------------------------------------------------------
def material(name, color, rough=0.5, metallic=0.0, emission=None, strength=0.0,
             transmission=0.0):
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        nt.links.new(bsdf.outputs[0], out.inputs[0])

    def put(names, value):
        for n in names:
            if n in bsdf.inputs:
                bsdf.inputs[n].default_value = value
                return

    put(["Base Color"], (*color, 1.0))
    put(["Roughness"], rough)
    put(["Metallic"], metallic)
    if emission is not None:
        put(["Emission Color", "Emission"], (*emission, 1.0))
        put(["Emission Strength"], strength)
    if transmission:
        put(["Transmission Weight", "Transmission"], transmission)
    return m


M_ORANGE = material("ASA orange", (1.0, 0.27, 0.015), rough=0.42)
M_WHITE = material("ASA weiss", (0.86, 0.86, 0.83), rough=0.48)
M_PAINT = material("Markierung weiss", (0.93, 0.93, 0.91), rough=0.5)
M_BLACK = material("schwarz", (0.015, 0.015, 0.017), rough=0.55)
M_RUBBER = material("Dichtung", (0.02, 0.02, 0.02), rough=0.8)
M_STEEL = material("Stahl", (0.55, 0.56, 0.58), rough=0.32, metallic=1.0)
M_DARKSTEEL = material("Schraube", (0.12, 0.12, 0.13), rough=0.35, metallic=1.0)
M_GOLD = material("Lötauge", (0.95, 0.68, 0.25), rough=0.3, metallic=1.0)
M_PCB = material("Platine schwarz", (0.02, 0.025, 0.03), rough=0.45)
M_PCB_BLUE = material("Platine blau", (0.01, 0.07, 0.32), rough=0.4)
M_PCB_RED = material("Platine rot", (0.45, 0.02, 0.03), rough=0.4)
M_LED = material("LED grün", (0.1, 0.9, 0.25), rough=0.3,
                 emission=(0.1, 1.0, 0.25), strength=4.0)
M_CELL = material("Zelle", (0.05, 0.33, 0.16), rough=0.35)
M_STAKE = material("Stab", (0.1, 0.11, 0.12), rough=0.4)
M_FLAG_O = material("Schirm orange", (1.0, 0.25, 0.01), rough=0.85)
M_FLAG_W = material("Schirm weiss", (0.92, 0.92, 0.9), rough=0.85)
M_ANT = material("Antennenfolie", (0.28, 0.16, 0.05), rough=0.4)
M_BEIGE = material("Widerstand", (0.75, 0.62, 0.42), rough=0.5)
WIRE_COLORS = {
    "rot": (0.7, 0.02, 0.02), "schwarz": (0.02, 0.02, 0.02), "gelb": (0.9, 0.7, 0.02),
    "blau": (0.02, 0.15, 0.7), "gruen": (0.02, 0.45, 0.1), "weiss": (0.85, 0.85, 0.85),
    "orange": (0.9, 0.3, 0.02), "braun": (0.25, 0.1, 0.03), "violett": (0.35, 0.05, 0.5),
    "grau": (0.4, 0.4, 0.4),
}
M_WIRE = {k: material("Draht " + k, v, rough=0.45) for k, v in WIRE_COLORS.items()}


# --- Bausteine -----------------------------------------------------------
def rounded_rect(w, h, r, cx=0.0, cy=0.0, seg=12):
    pts = []
    for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        ox, oy = cx + sx * (w / 2 - r), cy + sy * (h / 2 - r)
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg)
            pts.append((ox + r * math.cos(a), oy + r * math.sin(a)))
    return pts


def circle(cx, cy, r, seg=64):
    return [(cx + r * math.cos(2 * math.pi * i / seg), cy + r * math.sin(2 * math.pi * i / seg))
            for i in range(seg)]


def lug_outline():
    r, seg = 10.0, 12
    pts = [(LUG_X0, -LUG_W / 2)]
    for cy, a0 in ((-LUG_W / 2 + r, -90), (LUG_W / 2 - r, 0)):
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg)
            pts.append((LUG_X1 - r + r * math.cos(a), cy + r * math.sin(a)))
    pts.append((LUG_X0, LUG_W / 2))
    return pts


def prism(name, outlines, z0, height, mat, bevel=0.6, parent=root):
    """Gerades Prisma aus einer oder mehreren Umrisslinien (innere werden zu Löchern)."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "2D"
    cu.fill_mode = "BOTH"
    bevel = min(bevel, height / 2 - 0.01)
    cu.extrude = height / 2 - bevel
    cu.bevel_depth = bevel
    cu.bevel_resolution = 3
    cu.offset = -bevel
    for pts in outlines:
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for p, (x, y) in zip(sp.points, pts):
            p.co = (x, y, 0.0, 1.0)
        sp.use_cyclic_u = True
    o = bpy.data.objects.new(name, cu)
    o.location = (0.0, 0.0, z0 + height / 2)
    cu.materials.append(mat)
    return link(o, parent)


def box(name, size, loc, mat, bevel=0.0, parent=root, rot=(0.0, 0.0, 0.0)):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    o.location, o.rotation_euler = loc, rot
    me.materials.append(mat)
    if bevel > 0:
        mod = o.modifiers.new("Fase", "BEVEL")
        mod.width, mod.segments = bevel, 3
    return link(o, parent)


def cylinder(name, radius, depth, loc, mat, parent=root, rot=(0.0, 0.0, 0.0), seg=48):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=radius, radius2=radius,
                          depth=depth)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    o.location, o.rotation_euler = loc, rot
    me.materials.append(mat)
    mod = o.modifiers.new("Kanten", "EDGE_SPLIT")
    mod.split_angle = math.radians(40)
    return link(o, parent)


def sphere(name, radius, loc, mat, parent=root):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=radius)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    o.location = loc
    me.materials.append(mat)
    return link(o, parent)


_font = None


def text(name, body, size, loc, mat, extrude=0.3, rot=(0.0, 0.0, 0.0), parent=root,
         spacing=1.0):
    global _font
    cu = bpy.data.curves.new(name, "FONT")
    cu.body, cu.size, cu.extrude = body, size, extrude
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    cu.space_character = spacing
    try:
        if _font is None:
            _font = bpy.data.fonts.load(FONT_BOLD)
        cu.font = _font
    except Exception:
        pass
    o = bpy.data.objects.new(name, cu)
    o.location, o.rotation_euler = loc, rot
    cu.materials.append(mat)
    return link(o, parent)


def wire(name, pts, radius, mat, parent=root, cyclic=False):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = radius, 4, 24
    cu.use_fill_caps = True
    sp = cu.splines.new("NURBS")
    sp.points.add(len(pts) - 1)
    for p, co in zip(sp.points, pts):
        p.co = (co[0], co[1], co[2], 1.0)
    sp.order_u = min(4, len(pts))
    sp.use_cyclic_u = cyclic
    sp.use_endpoint_u = not cyclic
    o = bpy.data.objects.new(name, cu)
    cu.materials.append(mat)
    return link(o, parent)


OUTER = rounded_rect(L, W, R)
INNER = rounded_rect(L - 2 * T, W - 2 * T, R - T)
SLOT = rounded_rect(7.0, 18.0, 3.4, cx=SLOT_X)


# --- Gehäuseboden --------------------------------------------------------
def build_base():
    prism("Boden Wand", [OUTER, INNER], 0.0, HB, M_WHITE, bevel=1.0)
    prism("Boden Platte", [rounded_rect(L - 2 * T + 1, W - 2 * T + 1, R - T)], 0.2, T, M_WHITE,
          bevel=0.05)
    prism("Boden Öse", [lug_outline(), SLOT], 0.0, HB, M_WHITE, bevel=1.0)
    prism("Dichtung", [rounded_rect(L - 1.4, W - 1.4, R - 0.7),
                       rounded_rect(L - 2 * T + 0.6, W - 2 * T + 0.6, R - T + 0.3)],
          HB - 0.1, GAP + 0.2, M_RUBBER, bevel=0.2)
    for i, (x, y) in enumerate(SCREWS):
        cylinder(f"Schraubdom {i}", 3.2, HB - T, (x, y, T + (HB - T) / 2), M_WHITE)
    # Postennummer auf der Vorderseite
    text("Nummer vorn", "31", 21.0, (40.0, -W / 2 - 0.15, HB / 2), M_ORANGE, extrude=0.3,
         rot=(math.radians(90), 0.0, 0.0))


# --- Deckel --------------------------------------------------------------
def build_lid(parent, hollow):
    if hollow:
        prism("Deckel Wand", [OUTER, INNER], 0.0, HL, M_ORANGE, bevel=1.0, parent=parent)
        prism("Deckel Platte", [rounded_rect(L - 2 * T + 1, W - 2 * T + 1, R - T)], HL - T,
              T - 0.2, M_ORANGE, bevel=0.05, parent=parent)
    else:
        prism("Deckel", [OUTER], 0.0, HL, M_ORANGE, bevel=1.4, parent=parent)
    prism("Deckel Öse", [lug_outline(), SLOT], 0.0, HL, M_ORANGE, bevel=1.0, parent=parent)
    if hollow:
        return
    z = HL
    # Stempelfeld: Ring über der Antenne des Lesers
    prism("Stempelfeld Ring", [circle(XS, 0, 26), circle(XS, 0, 22.5)], z - 0.3, 0.8, M_PAINT,
          bevel=0.15, parent=parent)
    prism("Stempelfeld Punkt", [circle(XS, 0, 3.2, seg=32)], z - 0.3, 0.8, M_PAINT, bevel=0.15,
          parent=parent)
    # Lichtfenster: die LED scheint durch eine dünne Wand
    prism("Lichtfenster", [rounded_rect(20.0, 4.6, 2.3, cx=XS, cy=-33.0)], z - 0.4, 0.7, M_LED,
          bevel=0.1, parent=parent)
    # Postennummer
    text("Nummer oben", "31", 43.0, (40.0, 2.0, z + 0.3), M_PAINT, extrude=0.35, parent=parent)
    text("Schriftzug", "POSTENFUCHS", 5.2, (40.0, -31.0, z + 0.12), M_PAINT, extrude=0.15,
         parent=parent, spacing=1.25)
    for i, (x, y) in enumerate(SCREWS):
        cylinder(f"Schraube {i}", 3.1, 0.6, (x, y, z + 0.1), M_DARKSTEEL, parent=parent)
        cylinder(f"Innensechskant {i}", 1.5, 0.7, (x, y, z + 0.12), M_BLACK, parent=parent, seg=6)


# --- Leser im Deckel (Koordinaten des Deckels, Decke bei z = HL - T) -----
def build_reader(parent):
    zc = HL - T                       # Unterseite der Deckelplatte
    box("RC522 Platine", (40.0, 60.0, 1.6), (XS, 0.0, zc - 1.6), M_PCB_BLUE, parent=parent)
    zt = zc - 2.4                     # Bauteilseite, zeigt ins Gehäuse
    for k, (w, h) in enumerate(((36.0, 44.0), (33.0, 41.0), (30.0, 38.0))):
        prism(f"Antenne {k}", [rounded_rect(w, h, 3.0, cx=XS, cy=-6.0),
                               rounded_rect(w - 1.4, h - 1.4, 2.3, cx=XS, cy=-6.0)],
              zt - 0.1, 0.12, M_GOLD, bevel=0.01, parent=parent)
    box("RC522 Chip", (5.0, 5.0, 1.0), (XS - 4.0, 21.5, zt - 0.5), M_BLACK, parent=parent)
    box("RC522 Quarz", (8.0, 3.2, 2.4), (XS + 9.0, 21.5, zt - 1.2), M_STEEL, bevel=0.5,
        parent=parent)
    box("RC522 Stiftleiste", (20.3, 2.5, 2.6), (XS, 28.2, zt - 1.3), M_BLACK, parent=parent)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cylinder("RC522 Halter", 2.2, 2.6, (XS + sx * 17.0, sy * 27.0, zc - 1.3), M_ORANGE,
                     parent=parent)


# --- Innenleben im Boden -------------------------------------------------
PCB_X, PCB_Z = -37.0, 7.0            # Mitte der Platine, Unterkante
PCB_TOP = PCB_Z + 1.6


def col(i):
    """x-Position der Lochspalte i (0 bis 29) der Rasterplatine."""
    return PCB_X + (i - 14.5) * 2.54


ROWS = [s * (3.81 + k * 2.54) for s in (1, -1) for k in range(5)]
RAILS = [19.05, 21.59, -19.05, -21.59]


def build_inside():
    labels = {}
    box("Rasterplatine", (84.0, 54.0, 1.6), (PCB_X, 0.0, PCB_Z + 0.8), M_PCB, bevel=0.2)
    # Lötaugen im Steckbrett-Raster
    me = bpy.data.meshes.new("Lötaugen")
    bm = bmesh.new()
    for i in range(30):
        for y in ROWS + RAILS:
            if y in RAILS and i % 6 == 5:
                continue
            bmesh.ops.create_circle(bm, cap_ends=True, segments=8, radius=0.8,
                                    matrix=Matrix.Translation((col(i), y, PCB_TOP + 0.03)))
    bm.to_mesh(me)
    bm.free()
    pads = bpy.data.objects.new("Lötaugen", me)
    me.materials.append(M_GOLD)
    link(pads, root)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cylinder("Abstandshalter", 2.6, PCB_Z - T, (PCB_X + sx * 38.0, sy * 23.5,
                                                         T + (PCB_Z - T) / 2), M_WHITE)

    # XIAO ESP32-C3 auf zwei Buchsenleisten (Spalten 1 bis 7)
    xc, y1, y2 = col(4), 6.35, -8.89
    for y in (y1, y2):
        box("Buchsenleiste", (17.8, 2.5, 8.5), (xc, y, PCB_TOP + 4.25), M_BLACK, bevel=0.2)
    zx = PCB_TOP + 8.5 + 2.6
    yc = (y1 + y2) / 2
    box("XIAO Platine", (21.0, 17.8, 1.2), (xc, yc, zx), M_BLACK, bevel=0.3)
    for y in (y1, y2):
        for k in range(7):
            cylinder("XIAO Lötpunkt", 0.75, 0.5, (xc + (k - 3) * 2.54, y, zx + 0.75), M_STEEL,
                     seg=12)
    box("XIAO Schirmblech", (10.5, 10.0, 2.2), (xc + 3.5, yc, zx + 1.7), M_STEEL, bevel=0.4)
    box("XIAO USB-C", (7.4, 9.0, 3.2), (xc - 7.6, yc, zx + 2.2), M_STEEL, bevel=0.8)
    labels["xiao"] = (xc + 3.5, yc, zx + 3.0)
    # Antenne des XIAO: Folie an der Rückwand, dünnes Kabel zum Board
    box("Antennenfolie", (28.0, 0.3, 7.0), (-64.0, W / 2 - T - 0.2, 21.0), M_ANT)
    wire("Antennenkabel", [(xc + 9.5, yc + 3.0, zx + 1.0), (xc + 16.0, 16.0, zx + 6.0),
                           (-60.0, 30.0, 23.0), (-62.0, W / 2 - T - 0.6, 21.0)], 0.45,
         M_WIRE["grau"])
    labels["antenne"] = (-68.0, W / 2 - T - 0.4, 21.0)

    # DS3231-Uhr in Raspberry-Pi-Bauform, steckt senkrecht auf fünf Stiften
    xd, yd = col(14), 8.89
    box("Uhr Buchse", (12.7, 2.5, 8.5), (xd, yd, PCB_TOP + 4.25), M_BLACK, bevel=0.2)
    box("Uhr Platine", (14.0, 1.2, 13.0), (xd, yd + 1.9, PCB_TOP + 8.5), M_PCB_BLUE)
    cylinder("Uhr Stützzelle", 4.2, 2.6, (xd, yd + 3.8, PCB_TOP + 10.5), M_STEEL,
             rot=(math.radians(90), 0.0, 0.0))
    labels["uhr"] = (xd, yd + 2.0, PCB_TOP + 15.0)

    # Summer, LED mit Vorwiderstand, Diode
    xb = col(22) + 1.27
    cylinder("Summer", 6.0, 8.5, (xb, -2.5, PCB_TOP + 4.25), M_BLACK)
    cylinder("Summer Öffnung", 1.1, 0.2, (xb, -2.5, PCB_TOP + 8.55), M_DARKSTEEL, seg=24)
    labels["summer"] = (xb, -2.5, PCB_TOP + 8.6)
    xl, yl = col(13), -21.59
    cylinder("LED Körper", 2.5, 5.0, (xl, yl, PCB_TOP + 5.5), M_LED, seg=32)
    sphere("LED Kuppe", 2.5, (xl, yl, PCB_TOP + 8.0), M_LED)
    cylinder("LED Kragen", 2.9, 1.0, (xl, yl, PCB_TOP + 3.5), M_LED, seg=32)
    labels["led"] = (xl, yl, PCB_TOP + 10.0)
    cylinder("Vorwiderstand", 1.1, 6.0, (col(17), -16.5, PCB_TOP + 1.3), M_BEIGE,
             rot=(0.0, math.radians(90), 0.0), seg=16)
    xdi = col(27)
    cylinder("Diode", 1.35, 5.2, (xdi, 11.43, PCB_TOP + 1.5), M_BLACK,
             rot=(0.0, math.radians(90), 0.0), seg=16)
    cylinder("Diode Ring", 1.4, 0.9, (xdi + 1.7, 11.43, PCB_TOP + 1.5), M_STEEL,
             rot=(0.0, math.radians(90), 0.0), seg=16)
    labels["diode"] = (xdi, 11.43, PCB_TOP + 3.0)

    # Drahtbrücken aus Schaltdraht, flach auf der Platine
    bridges = [(9, 11.43, 19, 11.43, "rot"), (9, -11.43, 20, -11.43, "gelb"),
               (10, 13.97, 13, 13.97, "blau"), (17, 6.35, 21, 6.35, "gruen"),
               (9, -13.97, 12, -13.97, "weiss"), (20, 13.97, 26, 13.97, "orange"),
               (8, 19.05, 8, 11.43, "rot"), (9, -19.05, 9, -13.97, "schwarz"),
               (24, 8.89, 28, 8.89, "blau"), (15, -6.35, 19, -6.35, "gelb")]
    for k, (i1, ya, i2, yb, c) in enumerate(bridges):
        xa, xb2 = col(i1), col(i2)
        cx, cy = (xa + xb2) / 2, (ya + yb) / 2
        sx, sy = abs(xb2 - xa) + 1.2, abs(yb - ya) + 1.2
        box(f"Drahtbrücke {k}", (sx, sy, 1.3), (cx, cy, PCB_TOP + 0.75), M_WIRE[c], bevel=0.4)
    labels["platine"] = (col(23), -13.0, PCB_TOP + 0.5)

    # Batteriehalter für 4 × AA mit Schalter
    bx = 39.0
    box("Batteriehalter", (66.0, 60.0, 13.0), (bx, 0.0, T + 6.5), M_BLACK, bevel=0.8)
    for k in range(4):
        y = (k - 1.5) * 14.5
        cylinder(f"Zelle {k}", 7.1, 48.0, (bx - 3.0, y, T + 1.5 + 7.1), M_CELL,
                 rot=(0.0, math.radians(90), 0.0))
        cylinder(f"Zelle Kappe {k}", 6.8, 50.0, (bx - 3.0, y, T + 1.5 + 7.1), M_STEEL,
                 rot=(0.0, math.radians(90), 0.0))
        s = 1 if k % 2 == 0 else -1
        cylinder(f"Zelle Pol {k}", 2.6, 1.6, (bx - 3.0 + s * 25.5, y, T + 1.5 + 7.1), M_STEEL,
                 rot=(0.0, math.radians(90), 0.0), seg=24)
    box("Schalter", (5.0, 11.0, 3.0), (bx + 28.5, 18.0, T + 14.0), M_DARKSTEEL, bevel=0.3)
    box("Schalterhebel", (3.0, 4.0, 3.0), (bx + 28.5, 20.5, T + 16.5), M_WHITE, bevel=0.3)
    labels["batterie"] = (bx - 3.0, -7.25, T + 16.0)
    wire("Litze rot", [(bx - 33.0, 22.0, T + 11.0), (bx - 36.0, 24.0, 24.0), (xdi + 6.0, 20.0, 22.0),
                       (xdi + 2.5, 11.43, PCB_TOP + 2.0)], 0.7, M_WIRE["rot"])
    wire("Litze schwarz", [(bx - 33.0, -22.0, T + 11.0), (bx - 36.0, -25.0, 24.0),
                           (col(28), -24.0, 20.0), (col(28), -19.05, PCB_TOP + 0.5)], 0.7,
         M_WIRE["schwarz"])
    labels["dichtung"] = (-64.0, -W / 2 + 1.6, HB + 0.4)
    labels["oese"] = (SLOT_X, 0.0, HB)
    return labels


# --- Postenständer mit Schirm und Sicherung (nur Ansicht "hero") ---------
def build_stand(with_flag):
    cylinder("Aufnahme", 17.0, 26.0, (0.0, 0.0, -13.0), M_WHITE, seg=64)
    prism("Aufnahme Kragen", [circle(0, 0, 21.0)], -4.0, 4.0, M_WHITE, bevel=1.0)
    cylinder("Stab", 9.5, 1200.0, (0.0, 0.0, -26.0 - 600.0), M_STAKE, seg=48)
    build_cable()
    if not with_flag:
        return
    # Postenschirm: dreiseitig, 30 × 30 cm, diagonal weiß und orange geteilt
    side, top, bottom = 300.0, -85.0, -385.0
    rad = side / math.sqrt(3)
    corners = [(rad * math.cos(math.radians(a)), rad * math.sin(math.radians(a)))
               for a in (150, 270, 30)]
    me = bpy.data.meshes.new("Postenschirm")
    bm = bmesh.new()
    for k in range(3):
        (xa, ya), (xb, yb) = corners[k], corners[(k + 1) % 3]
        a_top, b_top = bm.verts.new((xa, ya, top)), bm.verts.new((xb, yb, top))
        a_bot, b_bot = bm.verts.new((xa, ya, bottom)), bm.verts.new((xb, yb, bottom))
        a_bot2, b_top2 = bm.verts.new((xa, ya, bottom)), bm.verts.new((xb, yb, top))
        f1 = bm.faces.new((a_top, a_bot, b_top))        # oben links: weiß
        f2 = bm.faces.new((b_top2, a_bot2, b_bot))      # unten rechts: orange
        f1.material_index, f2.material_index = 0, 1
    bm.to_mesh(me)
    bm.free()
    flag = bpy.data.objects.new("Postenschirm", me)
    me.materials.append(M_FLAG_W)
    me.materials.append(M_FLAG_O)
    link(flag, root)
    for k, (x, y) in enumerate(corners):
        wire(f"Aufhängung {k}", [(x, y, top), (x * 0.5, y * 0.5, top + 18.0),
                                 (x * 0.08, y * 0.08, top + 34.0)], 0.6, M_WIRE["weiss"])


def build_cable():
    # Drahtseil durch die Öse und um den Stab, oben mit einer Pressklemme geschlossen
    ztop = HB + GAP + HL + 5.0
    pts = [(SLOT_X, 1.8, ztop), (SLOT_X, 1.8, 10.0), (SLOT_X, 2.0, -18.0), (78.0, 9.0, -40.0),
           (40.0, 16.0, -47.0), (4.0, 17.0, -49.0), (-15.0, 9.0, -49.5), (-15.0, -9.0, -49.5),
           (4.0, -17.0, -49.0), (40.0, -16.0, -47.0), (78.0, -9.0, -40.0),
           (SLOT_X, -2.0, -18.0), (SLOT_X, -1.8, 10.0), (SLOT_X, -1.8, ztop)]
    wire("Drahtseil", pts, 0.9, M_STEEL)
    cylinder("Pressklemme", 3.4, 9.0, (SLOT_X, 0.0, ztop + 0.5), M_STEEL,
             rot=(math.radians(90), 0.0, 0.0), seg=32)


# --- Licht, Kamera, Ausgabe ----------------------------------------------
def area_light(name, loc_mm, target_mm, size_m, power):
    li = bpy.data.lights.new(name, "AREA")
    li.energy, li.size = power, size_m
    o = bpy.data.objects.new(name, li)
    o.location = Vector(loc_mm) * 0.001
    d = Vector(target_mm) * 0.001 - o.location
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    coll.objects.link(o)


def camera(loc_mm, target_mm, lens):
    cam = bpy.data.cameras.new("Kamera")
    cam.lens, cam.clip_start, cam.clip_end = lens, 0.01, 50.0
    o = bpy.data.objects.new("Kamera", cam)
    o.location = Vector(loc_mm) * 0.001
    d = Vector(target_mm) * 0.001 - o.location
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    coll.objects.link(o)
    scene.camera = o
    return o


def setup_world(strength):
    w = bpy.data.worlds.new("Welt")
    scene.world = w
    try:
        w.use_nodes = True
    except Exception:
        pass
    bg = next((n for n in w.node_tree.nodes if n.type == "BACKGROUND"), None)
    if bg is None:
        w.node_tree.nodes.clear()
        out = w.node_tree.nodes.new("ShaderNodeOutputWorld")
        bg = w.node_tree.nodes.new("ShaderNodeBackground")
        w.node_tree.links.new(bg.outputs[0], out.inputs[0])
    bg.inputs[0].default_value = (0.9, 0.93, 1.0, 1.0)
    bg.inputs[1].default_value = strength


labels = {}
build_base()
lid = bpy.data.objects.new("Deckelgruppe", None)
link(lid, root)

if VIEW in ("hero", "posten"):
    lid.location = (0.0, 0.0, HB + GAP)
    build_lid(lid, hollow=False)
    build_stand(with_flag=(VIEW == "posten"))
    setup_world(0.22)
    if VIEW == "hero":
        res = (2000, 1400)
        cam = camera((-300.0, -520.0, 500.0), (16.0, 0.0, -14.0), 92.0)
    else:
        res = (1500, 1900)
        cam = camera((-638.0, -1060.0, 421.0), (0.0, 0.0, -172.0), 80.0)
    area_light("Hauptlicht", (-500, -500, 800), (0, 0, 0), 0.9, 23.0)
    area_light("Aufheller", (700, -500, 150), (0, 0, -100), 1.2, 6.0)
    area_light("Kante", (300, 700, 500), (0, 0, 0), 0.8, 14.0)
else:
    YL = W + 30.0                    # Deckel liegt umgedreht hinter dem Boden
    lid.location = (0.0, YL, HL)
    lid.rotation_euler = (math.pi, 0.0, 0.0)
    build_lid(lid, hollow=True)
    build_reader(lid)
    labels = build_inside()
    labels["leser"] = (XS + 8.0, YL + 6.0, HL - (HL - T - 2.5))
    labels["deckel"] = (60.0, YL, T + 0.2)
    # Flachbandkabel vom Leser zur Platine
    for k, c in enumerate(("braun", "rot", "orange", "gelb", "gruen", "blau", "violett", "grau")):
        x = XS + (k - 3.5) * 2.3
        xp = col(11) + k * 1.3
        wire(f"Ader {k}", [(x, YL - 28.2, 6.8), (x, YL - 36.0, 9.0), (x, YL - 44.0, 26.0),
                           (xp, 52.0, 46.0), (xp, 38.0, 46.0), (xp, 29.0, 30.0),
                           (xp, 24.5, PCB_TOP + 6.0), (xp, 24.0, PCB_TOP + 0.5)], 0.55, M_WIRE[c])
    labels["kabel"] = (XS, 47.0, 43.0)
    # Tischfläche, die nur Schatten zeigt
    me = bpy.data.meshes.new("Tisch")
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=3000.0)
    bm.to_mesh(me)
    bm.free()
    table = bpy.data.objects.new("Tisch", me)
    table.location = (0.0, 0.0, -0.05)
    link(table, root)
    table.is_shadow_catcher = True
    setup_world(0.22)
    res = (2200, 1500)
    cam = camera((-250.0, -470.0, 560.0), (12.0, 54.0, 6.0), 70.0)
    area_light("Hauptlicht", (-450, -300, 900), (0, 50, 0), 1.0, 28.0)
    area_light("Aufheller", (700, -200, 400), (0, 50, 0), 1.2, 8.0)
    area_light("Kante", (100, 800, 500), (0, 50, 0), 0.8, 12.0)

scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = SAMPLES
scene.cycles.use_denoising = True
scene.render.film_transparent = True
scene.render.resolution_x, scene.render.resolution_y = res
scene.render.resolution_percentage = int(100 * RES_SCALE)
try:
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Punchy"
except Exception as e:
    print("Hinweis Farbmanagement:", e)
try:
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
except Exception as e:
    print("Hinweis Ausgabeformat:", e)
scene.render.filepath = OUT

bpy.context.view_layer.update()
if labels:
    pts = {}
    for key, p in labels.items():
        v = world_to_camera_view(scene, cam, Vector(p) * 0.001)
        pts[key] = [float(v.x), float(1.0 - v.y)]
    with open(OUT + ".json", "w", encoding="utf-8") as f:
        json.dump(pts, f, indent=1)

bpy.ops.render.render(write_still=True)
print("Bild geschrieben:", OUT)
