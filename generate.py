#!/usr/bin/env python3
"""Front page of THE WORLD for Sunday 29 November 2026.

Draws a one-page newspaper summary of the day's world news with
Pillow and the DejaVu fonts shipped on this machine. Run it and it
writes entry.png beside itself. The output is deterministic: every
run writes the same bytes.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
PAPER = (253, 251, 244)
INK = (18, 18, 18)
RED = (172, 32, 32)
NAVY = (26, 52, 102)
GOLD = (214, 178, 60)
DARK = (16, 22, 36)
GREY = (96, 92, 84)
ORANGE = (232, 126, 20)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

MARGIN = 36
RIGHT = W - MARGIN


def fnt(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, font, max_w):
    """Split text into lines that fit max_w pixels, word by word."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(d, lines, font, x, y, fill, leading):
    """Draw lines from (x, y); return the y just below the block."""
    for line in lines:
        d.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def hrule(d, y, weight, x0=MARGIN, x1=RIGHT, fill=INK):
    d.rectangle([x0, y, x1, y + weight - 1], fill=fill)


def spaced(d, text, font, cx, y, fill, gap=7):
    """Draw text centred on cx with extra space between letters."""
    widths = [d.textlength(ch, font=font) for ch in text]
    total = sum(widths) + gap * (len(text) - 1)
    x = cx - total / 2
    for ch, w in zip(text, widths):
        d.text((x, y), ch, font=font, fill=fill)
        x += w + gap


# ---------------------------------------------------------------- icons
# Each icon draws inside a square whose top-left is (x, y) and whose
# side is s. They are simple line-and-shape pictograms, no images.

def icon_globe(d, x, y, s, fill=NAVY):
    cx, cy, r = x + s / 2, y + s / 2, s / 2 - 1
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=fill, width=3)
    d.ellipse([cx - r * 0.42, cy - r, cx + r * 0.42, cy + r],
              outline=fill, width=2)
    d.line([cx - r, cy, cx + r, cy], fill=fill, width=2)
    d.arc([cx - r, cy - r * 0.45, cx + r, cy + r * 0.45],
          0, 360, fill=fill, width=2)


def icon_ballot(d, x0, y0, x1, y1):
    """A ballot box with a paper sticking out of its slot."""
    paper = [(x0 + 72, y0 + 14), (x0 + 142, y0 - 2),
             (x0 + 160, y0 + 52), (x0 + 90, y0 + 66)]
    d.polygon(paper, fill=(255, 255, 255), outline=INK)
    d.line([(x0 + 100, y0 + 34), (x0 + 112, y0 + 46), (x0 + 136, y0 + 18)],
           fill=RED, width=4, joint="curve")
    d.rounded_rectangle([x0, y0 + 58, x1, y1], radius=16,
                        fill=NAVY, outline=INK, width=3)
    d.rectangle([x0 + 38, y0 + 70, x1 - 38, y0 + 80], fill=(8, 16, 40))
    d.line([(x0 + 48, y0 + 150), (x0 + 92, y0 + 196), (x0 + 178, y0 + 92)],
           fill=(255, 255, 255), width=14, joint="curve")


def icon_atom(d, x, y, s):
    cx, cy, r = x + s / 2, y + s / 2, s / 2 - 1
    d.ellipse([cx - r, cy - r * 0.38, cx + r, cy + r * 0.38],
              outline=NAVY, width=2)
    d.ellipse([cx - r * 0.38, cy - r, cx + r * 0.38, cy + r],
              outline=NAVY, width=2)
    d.ellipse([cx - 3.5, cy - 3.5, cx + 3.5, cy + 3.5], fill=RED)


def icon_burst(d, x, y, s):
    cx, cy, r = x + s / 2, y + s / 2, s / 2 - 1
    pts = []
    spikes = 10
    for i in range(spikes * 2):
        ang = math.pi * i / spikes
        rr = r if i % 2 == 0 else r * 0.42
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=ORANGE, outline=INK)
    d.ellipse([cx - r * 0.32, cy - r * 0.32, cx + r * 0.32, cy + r * 0.32],
              fill=INK)


def icon_seismo(d, x, y, s):
    pts = [(x, y + s * 0.55), (x + s * 0.18, y + s * 0.55),
           (x + s * 0.30, y + s * 0.12), (x + s * 0.42, y + s * 0.88),
           (x + s * 0.54, y + s * 0.30), (x + s * 0.66, y + s * 0.70),
           (x + s * 0.78, y + s * 0.55), (x + s, y + s * 0.55)]
    d.line(pts, fill=INK, width=2, joint="curve")
    d.line([x, y + s - 2, x + s, y + s - 2], fill=GREY, width=2)


def icon_shield(d, x, y, s):
    pts = [(x + s * 0.5, y), (x + s, y + s * 0.18),
           (x + s, y + s * 0.55), (x + s * 0.5, y + s),
           (x, y + s * 0.55), (x, y + s * 0.18)]
    d.polygon(pts, fill=NAVY, outline=INK)
    d.line([(x + s * 0.28, y + s * 0.52), (x + s * 0.44, y + s * 0.68),
            (x + s * 0.74, y + s * 0.34)],
           fill=(255, 255, 255), width=3, joint="curve")


def icon_drop(d, x, y, s):
    cx = x + s / 2
    d.polygon([(cx, y), (cx - s * 0.36, y + s * 0.42),
               (cx + s * 0.36, y + s * 0.42)], fill=INK)
    d.ellipse([x + s * 0.08, y + s * 0.34, x + s * 0.92, y + s * 0.98],
              fill=INK)
    d.polygon([(cx, y + s * 0.22), (cx - s * 0.18, y + s * 0.5),
               (cx + s * 0.18, y + s * 0.5)], fill=ORANGE)
    d.ellipse([x + s * 0.30, y + s * 0.48, x + s * 0.70, y + s * 0.82],
              fill=ORANGE)


def icon_drone(d, x, y, s):
    cx, cy = x + s / 2, y + s / 2
    d.line([x, y + s * 0.22, x + s, y + s * 0.78], fill=INK, width=3)
    d.line([x, y + s * 0.78, x + s, y + s * 0.22], fill=INK, width=3)
    for dx, dy in [(0, s * 0.22), (s, s * 0.78), (0, s * 0.78), (s, s * 0.22)]:
        d.ellipse([x + dx - s * 0.20, y + dy - 3,
                   x + dx + s * 0.20, y + dy + 3],
                  fill=GREY, outline=INK)
    d.ellipse([cx - s * 0.20, cy - s * 0.13, cx + s * 0.20, cy + s * 0.13],
              fill=INK)
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=RED)


# ---------------------------------------------------------------- layout

def story(d, x, col_w, y, kicker, headline, deck, icon):
    """One secondary story: kicker with icon, headline, deck.

    Returns the y just below the deck.
    """
    kf = fnt(SANS_B, 17)
    hf = fnt(SERIF_B, 29)
    df = fnt(SANS, 19)
    icon(d, x, y - 1, 22)
    d.text((x + 30, y), kicker, font=kf, fill=RED)
    y += 30
    y = para(d, wrap(d, headline, hf, col_w), hf, x, y, INK, 34)
    y += 6
    y = para(d, wrap(d, deck, df, col_w), df, x, y, (48, 48, 48), 24)
    return y


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead: globe beside the title, tagline below it
    title = "THE WORLD"
    tf = fnt(SERIF_B, 84)
    title_w = d.textlength(title, font=tf)
    group_w = 48 + 18 + title_w
    gx = (W - group_w) / 2
    icon_globe(d, gx, 62, 48)
    d.text((gx + 66, 58), title, font=tf, fill=INK)
    spaced(d, "ONE DAY \u00b7 ONE PAGE", fnt(SANS_B, 18), W / 2, 140, RED)
    hrule(d, 166, 3)

    # ---- date line
    df = fnt(SANS_B, 23)
    d.text((MARGIN, 180), "SUNDAY, 29 NOVEMBER 2026", font=df, fill=INK)
    tag = "THE DAY IN FULL"
    d.text((RIGHT - d.textlength(tag, font=df), 180), tag,
           font=df, fill=RED)
    hrule(d, 214, 1)

    # ---- lead story: Spain votes
    y = 232
    d.text((MARGIN, y), "SPAIN \u00b7 MADRID", font=fnt(SANS_B, 21), fill=RED)
    y += 32
    hf = fnt(SERIF_B, 46)
    lead_head = "Spain votes in snap poll that could put the far right in government"
    y = para(d, wrap(d, lead_head, hf, 620), hf, MARGIN, y, INK, 54)
    y += 12
    sf = fnt(SERIF, 23)
    lead_deck = ("38.7 million voters pick 350 MPs; the PP leads but needs "
                 "Vox for 176 seats.")
    y = para(d, wrap(d, lead_deck, sf, 620), sf, MARGIN, y, (48, 48, 48), 30)
    icon_ballot(d, 690, 244, 950, 500)
    y += 16
    hrule(d, y, 2)
    y += 18

    # ---- row two: three stories
    cols = [MARGIN, 359, 682]
    col_w = 305
    row2 = [
        ("TAIWAN \u00b7 TAIPEI",
         "Taiwan votes yes to nuclear power",
         "Referendum backs restarting reactors as voters pick local "
         "leaders; the KMT holds Taipei.",
         icon_atom),
        ("AFGHANISTAN \u00b7 KUNAR",
         "Blast at Afghan school kills 10",
         "About 100 wounded, mostly children, in a blast beside a "
         "school in Kunar province.",
         icon_burst),
        ("USA \u00b7 LOS ANGELES",
         "5.0 quake rattles Los Angeles",
         "Strongest tremor since 2014; flights diverted, dozens of "
         "aftershocks, no major damage.",
         icon_seismo),
    ]
    bottoms = []
    for (x, (kicker, head, deck, icon)) in zip(cols, row2):
        bottoms.append(story(d, x, col_w, y, kicker, head, deck, icon))
    for gx in (350, 673):
        d.line([gx, y + 4, gx, max(bottoms) - 4], fill=(200, 196, 186), width=1)
    hrule(d, max(bottoms) + 16, 2)

    # ---- row three: three stories
    row3 = [
        ("UNITED KINGDOM \u00b7 LONDON",
         "UK pensions hit by cyberattack",
         "The welfare department confirms a breach; services disrupted "
         "but payments continue.",
         icon_shield),
        ("ARGENTINA \u00b7 FALKLANDS",
         "Falklands oil drilling gets go-ahead",
         "The tribunal rejects Argentina's bid to halt the Sea Lion oil "
         "project off the islands.",
         icon_drop),
        ("UKRAINE \u00b7 KYIV",
         "Russia says it downed 1,246 drones",
         "Near-record nightly toll as both sides strike energy sites; "
         "Kyiv curbs damage reports.",
         icon_drone),
    ]
    y = max(bottoms) + 34
    bottoms = []
    for (x, (kicker, head, deck, icon)) in zip(cols, row3):
        bottoms.append(story(d, x, col_w, y, kicker, head, deck, icon))
    for gx in (350, 673):
        d.line([gx, y + 4, gx, max(bottoms) - 4], fill=(200, 196, 186), width=1)

    # ---- bottom ticker: the rest of the day in one dark strip
    bar_y = max(bottoms) + 18
    d.rectangle([0, bar_y, W, bar_y + 58], fill=DARK)
    tick = ("ALSO ON SUNDAY: Netanyahu and Eisenkot open unity talks "
            "\u00b7 Macy's 100th parade, a day late \u00b7 Albania protest "
            "clashes with police \u00b7 14 migrants die off the Canary Islands")
    tf = fnt(SANS, 18)
    lines = wrap(d, tick, tf, RIGHT - MARGIN)
    label = "ALSO ON SUNDAY: "
    ty = bar_y + 8
    for i, line in enumerate(lines[:2]):
        if i == 0 and line.startswith(label):
            d.text((MARGIN, ty), label, font=fnt(SANS_B, 18), fill=GOLD)
            lx = MARGIN + d.textlength(label, font=fnt(SANS_B, 18))
            d.text((lx, ty), line[len(label):], font=tf, fill=(255, 255, 255))
        else:
            d.text((MARGIN, ty), line, font=tf, fill=(255, 255, 255))
        ty += 24

    img.save(OUT, "PNG")
    return OUT


if __name__ == "__main__":
    print(build())
