# Postenfuchs – Bilder des konstruierten Gehäuses (Entwurf v0.1)
# SPDX-License-Identifier: CERN-OHL-S-2.0
#
# Rendert die Teile, die export.py --bilder DIR aus der Konstruktion schreibt.
# Anders als die Konzeptbilder zeigt dieses Skript keine frei gebaute Szene,
# sondern genau die Körper der Druckdateien. Nur die Bauteile im Inneren sind
# grobe Platzhalter.
#
# Aufruf:
#   blender -b -P render.py -- <DIR> <ansicht> <ausgabe.png> [samples] [skalierung]
#   ansicht: geschlossen, offen, explosion, stab

import json
import math
import os
import sys

import bmesh
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Euler, Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PARTS_DIR = argv[0]
VIEW = argv[1] if len(argv) > 1 else "geschlossen"
OUT = argv[2] if len(argv) > 2 else "/tmp/gehaeuse.png"
SAMPLES = int(argv[3]) if len(argv) > 3 else 96
RES_SCALE = float(argv[4]) if len(argv) > 4 else 1.0

with open(os.path.join(PARTS_DIR, "manifest.json"), encoding="utf-8") as f:
    MANIFEST = json.load(f)
LENGTH, WIDTH, HEIGHT = MANIFEST["size"]

# --- leere Szene, Maße in Millimetern unter einem skalierten Wurzelobjekt ---
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
coll = scene.collection

root = bpy.data.objects.new("root", None)
root.scale = (0.001, 0.001, 0.001)
coll.objects.link(root)


# --- Werkstoffe -----------------------------------------------------------
def material(name, color, rough=0.5, metallic=0.0, soft_edges=0.0):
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
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metallic
    if soft_edges > 0.0:
        # Gedruckte Kanten sind nie messerscharf. Der Knoten rundet sie nur im
        # Bild ab, die Geometrie bleibt die der Druckdatei.
        bevel = nt.nodes.new("ShaderNodeBevel")
        bevel.samples = 6
        bevel.inputs["Radius"].default_value = soft_edges * 0.001
        nt.links.new(bevel.outputs["Normal"], bsdf.inputs["Normal"])
    return m


MATERIALS = {
    "gehaeuse_orange": material("PETG orange", (1.0, 0.27, 0.015), rough=0.42, soft_edges=0.35),
    "gehaeuse_weiss": material("PETG weiß", (0.86, 0.86, 0.83), rough=0.48, soft_edges=0.35),
    "gehaeuse_grau": material("PETG grau", (0.2, 0.21, 0.22), rough=0.5, soft_edges=0.35),
    "schwarz": material("schwarz", (0.015, 0.015, 0.017), rough=0.55, soft_edges=0.3),
    "weiss": material("weiß", (0.93, 0.93, 0.91), rough=0.5),
    "gummi": material("Dichtschnur", (0.02, 0.02, 0.02), rough=0.85, soft_edges=0.5),
    "stahl": material("Stahl", (0.5, 0.51, 0.53), rough=0.32, metallic=1.0, soft_edges=0.15),
    "platine_schwarz": material("Platine schwarz", (0.02, 0.03, 0.035), rough=0.42,
                                soft_edges=0.1),
    "platine_blau": material("Platine blau", (0.01, 0.07, 0.32), rough=0.4, soft_edges=0.1),
    "holz": material("Rundstab", (0.52, 0.36, 0.2), rough=0.7),
}


# --- Lage der Gruppen je Ansicht -------------------------------------------
# Gruppe → (Verschiebung in mm, Drehung in Grad). Fehlt eine Gruppe, wird sie
# nicht gezeigt.
HOME = ((0.0, 0.0, 0.0), (0.0, 0.0, 0.0))
LID_Y = WIDTH + 52.0
if VIEW == "geschlossen":
    LAYOUT = {g: HOME for g in ("boden", "deckel", "dichtung", "platine", "batterie", "leser",
                                "schrauben")}
elif VIEW == "offen":
    # Deckel liegt umgedreht hinter dem Boden, der Leser steckt in seinen Schienen.
    flipped = ((0.0, LID_Y, HEIGHT), (180.0, 0.0, 0.0))
    LAYOUT = {"boden": HOME, "dichtung": HOME, "platine": HOME, "batterie": HOME,
              "deckel": flipped, "leser": flipped}
elif VIEW == "explosion":
    LAYOUT = {
        "stab": ((0.0, 0.0, -100.0), (0.0, 0.0, 0.0)),
        "stabhalter": ((0.0, 0.0, -52.0), (0.0, 0.0, 0.0)),
        "boden": HOME,
        "platine": ((0.0, 0.0, 62.0), (0.0, 0.0, 0.0)),
        "batterie": ((0.0, 0.0, 62.0), (0.0, 0.0, 0.0)),
        "dichtung": ((0.0, 0.0, 84.0), (0.0, 0.0, 0.0)),
        "leser": ((0.0, 0.0, 104.0), (0.0, 0.0, 0.0)),
        "deckel": ((0.0, 0.0, 140.0), (0.0, 0.0, 0.0)),
        "schrauben": ((0.0, 0.0, 182.0), (0.0, 0.0, 0.0)),
    }
elif VIEW == "stab":
    LAYOUT = {g: HOME for g in ("boden", "deckel", "dichtung", "platine", "batterie", "leser",
                                "schrauben", "stabhalter", "stab")}
else:
    raise SystemExit(f"Unbekannte Ansicht: {VIEW}")

groups = {}
for name, (offset, rotation) in LAYOUT.items():
    empty = bpy.data.objects.new("Gruppe " + name, None)
    empty.location = offset
    empty.rotation_euler = Euler([math.radians(a) for a in rotation])
    coll.objects.link(empty)
    empty.parent = root
    groups[name] = empty


# --- Teile laden ----------------------------------------------------------
def load(part):
    if part["group"] not in groups:
        return
    before = set(bpy.data.objects)
    bpy.ops.wm.stl_import(filepath=os.path.join(PARTS_DIR, part["file"]))
    obj = (set(bpy.data.objects) - before).pop()
    obj.name = part["name"]
    # Doppelte Ecken verschmelzen, damit Rundungen weich schattiert werden.
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
    bm.to_mesh(obj.data)
    bm.free()
    for poly in obj.data.polygons:
        poly.use_smooth = True
    split = obj.modifiers.new("Kanten", "EDGE_SPLIT")
    split.split_angle = math.radians(28.0)
    obj.data.materials.append(MATERIALS[part["material"]])
    obj.parent = groups[part["group"]]


for part in MANIFEST["parts"]:
    load(part)


# --- Tisch, Licht, Kamera --------------------------------------------------
def shadow_table(z_mm):
    me = bpy.data.meshes.new("Tisch")
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=3000.0)
    bm.to_mesh(me)
    bm.free()
    table = bpy.data.objects.new("Tisch", me)
    table.location = (0.0, 0.0, z_mm)
    coll.objects.link(table)
    table.parent = root
    table.is_shadow_catcher = True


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


setup_world(0.2)
if VIEW == "geschlossen":
    shadow_table(-0.05)
    res = (2200, 1500)
    cam = camera((-300.0, -560.0, 470.0), (4.0, 2.0, 12.0), 100.0)
    area_light("Hauptlicht", (-450, -450, 800), (0, 0, 0), 0.9, 9.0)
    area_light("Aufheller", (700, -450, 200), (0, 0, 10), 1.2, 6.0)
    area_light("Kante", (300, 700, 500), (0, 0, 0), 0.8, 6.5)
elif VIEW == "offen":
    shadow_table(-0.05)
    res = (2200, 1500)
    cam = camera((-250.0, -500.0, 600.0), (-8.0, 60.0, 0.0), 84.0)
    area_light("Hauptlicht", (-450, -300, 900), (0, 60, 0), 1.0, 19.0)
    area_light("Aufheller", (700, -200, 400), (0, 60, 0), 1.2, 8.0)
    area_light("Kante", (100, 800, 500), (0, 60, 0), 0.8, 9.0)
elif VIEW == "explosion":
    res = (1700, 2200)
    cam = camera((-560.0, -900.0, 520.0), (0.0, 0.0, 44.0), 74.0)
    area_light("Hauptlicht", (-600, -600, 900), (0, 0, 40), 1.2, 21.0)
    area_light("Aufheller", (800, -500, 100), (0, 0, 20), 1.5, 12.0)
    area_light("Kante", (300, 800, 600), (0, 0, 40), 1.0, 11.0)
else:
    res = (1700, 2200)
    cam = camera((-480.0, -780.0, 235.0), (0.0, 0.0, -84.0), 72.0)
    area_light("Hauptlicht", (-500, -500, 700), (0, 0, -40), 1.0, 15.0)
    area_light("Aufheller", (700, -500, -100), (0, 0, -80), 1.4, 10.0)
    area_light("Kante", (300, 700, 400), (0, 0, -40), 0.9, 9.0)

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

# --- Ankerpunkte für die Beschriftung --------------------------------------
bpy.context.view_layer.update()
points = {}
for name, anchor in MANIFEST["anchors"].items():
    group = groups.get(anchor["group"])
    if group is None:
        continue
    world = group.matrix_world @ Vector(anchor["point"])
    v = world_to_camera_view(scene, cam, world)
    points[name] = [float(v.x), float(1.0 - v.y)]
with open(OUT + ".json", "w", encoding="utf-8") as f:
    json.dump(points, f, indent=1)

bpy.ops.render.render(write_still=True)
print("Bild geschrieben:", OUT)
