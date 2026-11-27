# Postenfuchs – Hintergrund und Beschriftung für die gerenderten Konzeptbilder
# SPDX-License-Identifier: CERN-OHL-S-2.0
#
# Aufruf:
#   python3 beschriftung.py <ansicht> <roh.png> <ausgabe.png>
#   ansicht: "hero", "posten" oder "offen"
#
# Für die Ansicht "offen" liest das Skript die Ankerpunkte aus <roh.png>.json,
# die station_konzept.py beim Rendern schreibt.

import json
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

VIEW, RAW, OUT = sys.argv[1], sys.argv[2], sys.argv[3]

FONT_DIR = "/usr/share/fonts/opentype/inter/"
TOP, BOTTOM = (70, 84, 78), (26, 33, 31)      # Hintergrund: dunkles Waldgrün
INK, MUTED, ACCENT = (244, 246, 244), (176, 188, 182), (255, 122, 40)

LABELS = {
    "deckel": "Deckel, umgedreht",
    "leser": "RC522-Leser im Deckel,\ndirekt unter dem Stempelfeld",
    "kabel": "Kabel zum Leser",
    "antenne": "Antenne des XIAO",
    "uhr": "DS3231-Uhr",
    "xiao": "Seeed XIAO ESP32-C3\nauf Buchsenleisten",
    "led": "LED, scheint durch\nden Deckel",
    "platine": "Lötbare Platine im\nSteckbrett-Raster\nmit Drahtbrücken",
    "summer": "Summer",
    "diode": "Diode am 5-V-Eingang",
    "batterie": "4 × AA im Halter\nmit Schalter",
    "oese": "Öse durch Deckel und Boden\nfür Kabelbinder oder Drahtseil",
    "dichtung": "Dichtung",
}
# Feste Seitenzuordnung, damit sich die Linien nicht kreuzen
LEFT = ["leser", "antenne", "xiao", "led", "dichtung"]
RIGHT = ["deckel", "kabel", "uhr", "oese", "diode", "summer", "batterie", "platine"]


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
u = W / 2000.0                                  # Maßeinheit für Schrift und Abstände

if VIEW == "offen":
    with open(RAW + ".json", encoding="utf-8") as f:
        anchors = {k: (v[0] * W, v[1] * H) for k, v in json.load(f).items()}
    f_label = font("Inter-Medium.otf", round(27 * u))
    line_h = round(35 * u)

    def block_height(key):
        return line_h * (LABELS[key].count("\n") + 1)

    def place(keys, side):
        keys = sorted((k for k in keys if k in anchors), key=lambda k: anchors[k][1])
        total = sum(block_height(k) for k in keys)
        top, bottom = H * 0.13, H * 0.83
        gap = (bottom - top - total) / max(1, len(keys) - 1)
        y = top
        for k in keys:
            bh = block_height(k)
            ax, ay = anchors[k]
            if side == "left":
                tx = W * 0.2
                draw.multiline_text((tx, y), LABELS[k], font=f_label, fill=INK, anchor="ra",
                                    align="right", spacing=round(6 * u))
                ex = tx + 14 * u
            else:
                tx = W * 0.795
                draw.multiline_text((tx, y), LABELS[k], font=f_label, fill=INK, anchor="la",
                                    align="left", spacing=round(6 * u))
                ex = tx - 14 * u
            ey = y + bh / 2 - 3 * u
            draw.line((ex, ey, ax, ay), fill=MUTED, width=max(1, round(2 * u)))
            r = 6 * u
            draw.ellipse((ax - r, ay - r, ax + r, ay + r), fill=ACCENT, outline=INK,
                         width=max(1, round(1.5 * u)))
            y += bh + gap

    place(LEFT, "left")
    place(RIGHT, "right")

titles = {
    "hero": "Postenfuchs · Station",
    "posten": "Postenfuchs · Station am Posten",
    "offen": "Postenfuchs · Station, geöffnet",
}
f_title = font("Inter-ExtraBold.otf", round(46 * u))
f_sub = font("Inter-Medium.otf", round(25 * u))
x = round(64 * u)
y = H - round(120 * u) if VIEW == "offen" else round(52 * u)
draw.text((x, y), titles[VIEW], font=f_title, fill=INK)
draw.text((x, y + round(60 * u)),
          "Konzeptstudie vom 28.11.2026. Gehäuseform und Maße sind geschätzt, nichts davon ist konstruiert.",
          font=f_sub, fill=MUTED)

img.convert("RGB").save(OUT, optimize=True)
print("Bild geschrieben:", OUT)
