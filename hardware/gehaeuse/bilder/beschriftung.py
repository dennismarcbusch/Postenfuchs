# Postenfuchs – Hintergrund und Beschriftung für die Bilder des Gehäuses
# SPDX-License-Identifier: CERN-OHL-S-2.0
#
# Aufruf:
#   python3 beschriftung.py <ansicht> <roh.png> <ausgabe.png>
#   ansicht: geschlossen, offen, explosion, stab
#
# Das Skript liest die Ankerpunkte aus <roh.png>.json, die render.py schreibt.

import json
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

VIEW, RAW, OUT = sys.argv[1], sys.argv[2], sys.argv[3]

FONT_DIR = "/usr/share/fonts/opentype/inter/"
TOP, BOTTOM = (70, 84, 78), (26, 33, 31)      # Hintergrund: dunkles Waldgrün
INK, MUTED, ACCENT = (244, 246, 244), (176, 188, 182), (255, 122, 40)
LINE, SHADOW = (236, 240, 237), (30, 38, 35)

SUBTITLE = ("Entwurf v0.1 vom 29.11.2026, aus der Konstruktion gerendert. "
            "Bauteilmaße aus Datenblättern, noch nichts gedruckt.")

# Je Ansicht: Titel, Texte, feste Seitenzuordnung (damit sich die Linien nicht
# kreuzen) und der Bereich der Bildhöhe, über den die Texte verteilt werden.
VIEWS = {
    "geschlossen": {
        "title": "Postenfuchs · Gehäuse der Station",
        "labels": {
            "stempelfeld": "Stempelfeld über der\nAntenne des Lesers",
            "mutter": "Mutter M3, von außen\nseitlich eingeschoben",
            "lasche": "Lasche mit Gurtschlitz für\nKabelbinder oder Klettband",
            "oese": "Sicherungsöse durch\nDeckel und Boden",
            "nummer": "Nummernschild,\naufgeklebt",
            "schraube": "4 Schrauben M3 × 16,\naußerhalb der Dichtung",
        },
        "left": ["stempelfeld", "mutter", "lasche"],
        "right": ["oese", "nummer", "schraube"],
        "span": (0.17, 0.9),
        "title_at": "top",
    },
    "offen": {
        "title": "Postenfuchs · Gehäuse, geöffnet",
        "labels": {
            "leser": "RC522-Leser in Schienen,\nRückseite zum Deckel",
            "led": "Fassung für eine\n5-mm-LED",
            "xiao": "XIAO ESP32-C3\nauf Buchsenleisten",
            "klammer": "Klammer hält die\nPlatinenkante",
            "dichtung": "Dichtschnur 2 mm\nauf der Feder",
            "niederhalter": "Niederhalter für den\nBatteriehalter",
            "uhr": "Uhrmodul DS3231",
            "batterie": "Batteriehalter 4 × AA,\nMaße angenommen",
            "platine": "Lötbare Platine auf\nvier Eckauflagen",
        },
        "left": ["leser", "led", "xiao", "dichtung", "klammer"],
        "right": ["niederhalter", "uhr", "batterie", "platine"],
        "span": (0.17, 0.92),
        "title_at": "top",
    },
    "explosion": {
        "title": "Postenfuchs · Gehäuse, Einzelteile",
        "labels": {
            "schrauben": "4 Schrauben M3 × 16",
            "deckel": "Deckel",
            "leser": "Leser RC522",
            "dichtung": "Dichtschnur 2 mm",
            "platine": "Platine mit XIAO,\nUhr und Summer",
            "batterie": "Batteriehalter 4 × AA",
            "boden": "Boden",
            "stabhalter": "Stabhalter",
            "stab": "Rundstab 20 mm",
        },
        "left": ["leser", "platine", "stabhalter"],
        "right": ["schrauben", "deckel", "dichtung", "batterie", "boden", "stab"],
        "span": (0.13, 0.95),
        "title_at": "top",
    },
    "stab": {
        "title": "Postenfuchs · Station auf dem Stab",
        "labels": {
            "stabhalter": "Stabhalter,\neigenes Druckteil",
            "stab": "Rundstab 20 mm\nals Erdspieß",
            "rahmen": "Rahmen, mit 4 × M3 × 12\ndurch die Gurtschlitze\nverschraubt",
            "schirmoese": "Öse für die Schnur\ndes Postenschirms",
        },
        "left": ["stabhalter", "stab"],
        "right": ["rahmen", "schirmoese"],
        "span": (0.2, 0.9),
        "title_at": "top",
    },
}
view = VIEWS[VIEW]


def font(name, size):
    try:
        return ImageFont.truetype(FONT_DIR + name, size)
    except OSError:
        return ImageFont.load_default()


def background(size):
    w, h = size
    grad = Image.new("RGB", (1, h))
    for y in range(h):
        t = y / (h - 1)
        grad.putpixel((0, y), tuple(round(a + (b - a) * t) for a, b in zip(TOP, BOTTOM)))
    bg = grad.resize((w, h))
    # heller Schein hinter dem Motiv
    glow = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(glow)
    d.ellipse((w * 0.12, h * 0.02, w * 0.88, h * 0.86), fill=70)
    glow = glow.filter(ImageFilter.GaussianBlur(w * 0.14))
    light = Image.new("RGB", (w, h), (150, 170, 160))
    return Image.composite(light, bg, glow)


raw = Image.open(RAW).convert("RGBA")
W, H = raw.size
img = background((W, H)).convert("RGBA")
img.alpha_composite(raw)
draw = ImageDraw.Draw(img)
u = max(W, H) / 2200.0                          # Maßeinheit für Schrift und Abstände

with open(RAW + ".json", encoding="utf-8") as f:
    anchors = {k: (v[0] * W, v[1] * H) for k, v in json.load(f).items()}
labels = view["labels"]
f_label = font("Inter-Medium.otf", round(28 * u))
line_h = round(36 * u)
margin = round(64 * u)


def block_height(key):
    return line_h * (labels[key].count("\n") + 1)


def place(keys, side):
    keys = sorted((k for k in keys if k in anchors), key=lambda k: anchors[k][1])
    if not keys:
        return
    top, bottom = H * view["span"][0], H * view["span"][1]
    min_gap = 26 * u
    # Jeder Text steht möglichst auf Höhe seines Ankerpunkts. Texte, die sich
    # dabei überlappen würden, rücken nach unten, danach das Ganze zurück in
    # den erlaubten Bereich.
    tops = []
    for k in keys:
        wanted = anchors[k][1] * view.get("pull", 1.0) + (top + bottom) / 2 * (
            1.0 - view.get("pull", 1.0)) - block_height(k) / 2
        if tops:
            wanted = max(wanted, tops[-1] + block_height(keys[len(tops) - 1]) + min_gap)
        tops.append(max(wanted, top))
    overshoot = tops[-1] + block_height(keys[-1]) - bottom
    if overshoot > 0:
        tops[-1] -= overshoot
        for i in range(len(keys) - 2, -1, -1):
            tops[i] = min(tops[i], tops[i + 1] - block_height(keys[i]) - min_gap)
    for k, y in zip(keys, tops):
        bh = block_height(k)
        ax, ay = anchors[k]
        if side == "left":
            tx = margin
            draw.multiline_text((tx, y), labels[k], font=f_label, fill=INK, anchor="la",
                                align="left", spacing=round(6 * u))
            width = max(draw.textlength(line, font=f_label) for line in labels[k].split("\n"))
            ex = tx + width + 14 * u
        else:
            tx = W - margin
            draw.multiline_text((tx, y), labels[k], font=f_label, fill=INK, anchor="ra",
                                align="right", spacing=round(6 * u))
            width = max(draw.textlength(line, font=f_label) for line in labels[k].split("\n"))
            ex = tx - width - 14 * u
        ey = y + bh / 2 - 3 * u
        # Dunkle Unterlage, damit die Linie auch über hellen Teilen zu sehen ist
        draw.line((ex, ey, ax, ay), fill=SHADOW, width=max(3, round(5 * u)))
        draw.line((ex, ey, ax, ay), fill=LINE, width=max(1, round(2 * u)))
        r = 6 * u
        draw.ellipse((ax - r, ay - r, ax + r, ay + r), fill=ACCENT, outline=INK,
                     width=max(1, round(1.5 * u)))


place(view["left"], "left")
place(view["right"], "right")

f_title = font("Inter-ExtraBold.otf", round(46 * u))
f_sub = font("Inter-Medium.otf", round(25 * u))
y = H - round(128 * u) if view["title_at"] == "bottom" else round(52 * u)
draw.text((margin, y), view["title"], font=f_title, fill=INK)
# Lange Unterzeile bei Hochformat umbrechen
sub = SUBTITLE
if draw.textlength(sub, font=f_sub) > W - 2 * margin:
    sub = sub.replace(" gerendert. ", " gerendert.\n")
draw.multiline_text((margin, y + round(62 * u)), sub, font=f_sub, fill=MUTED,
                    spacing=round(6 * u))

img.convert("RGB").save(OUT, optimize=True)
print("Bild geschrieben:", OUT)
