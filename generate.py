#!/usr/bin/env python3
"""Render the news-image-20261129 entry: a one-page newspaper front page
summing up Sunday 29 November 2026, drawn with PIL from verified facts only.

Layout (1024 x 1024, newsprint style), flowed top to bottom so nothing
overlaps: masthead -> black date strip -> lead story (Spain votes) -> 2x2
story grid -> two mini stories (Falklands ruling, Ukraine drones) -> black
"also on Sunday" ticker. All text is set in DejaVu fonts present on the
system; no external assets, no network. Output is deterministic: same
bytes every run.

Facts (each checked against >= 2 independent sources, 29 Nov 2026):
- Spain: snap general election on Sunday 29 Nov; polls 09:00-20:00 CET;
  38.7m eligible; 350 Congress seats, 176 for a majority; PP leads polls,
  likely needs Vox. (Reuters, CNA, The Hindu, WION)
- Taiwan: local elections Sat 28 Nov; KMT 11, DPP 10, independent 1 of 22
  mayor/magistrate seats; DPP doubled from 5 in 2022; nuclear referendum
  passed, 7,434,677 yes vs 4,557,768 no (62.0%), turnout 62.79%.
  (Focus Taiwan/CNA, Channel News Asia, asdtw.org CEC data, Taiwan News)
- Afghanistan: blast beside Shagi Middle School, Asadabad, Kunar, Sat 28
  Nov ~10am; 10 killed, 110 wounded, mostly children; mining explosives
  depot, officials blame negligence. (AP, Al Jazeera, Dawn, CNN)
- Los Angeles: magnitude 5.0 quake Sat 28 Nov 09:30 PT, ~3.7 miles off
  Manhattan Beach; 40+ aftershocks incl. 4.5; biggest since 2014 La Habra
  5.1; no major damage or injuries; Delta jet aborted landing at LAX.
  (USGS via CNN, The Times, NY Post, AP)
- UK: DWP confirms deliberate cyberattack; pension/benefit portals taken
  offline after suspicious activity Thu 26 Nov night; payments continue;
  no evidence personal data compromised. (Reuters, Glasgow Times, CNA)
- Falklands: ITLOS rules 18-3 on Sat 28 Nov, rejecting Argentina's bid to
  halt the Sea Lion oil project; drilling not before Mar 2027.
  (Reuters, CNN, UN News, Al Jazeera)
- Ukraine: Russian drone attacks killed at least 10 civilians Sat 28 Nov,
  seven in Nizhyn; Russia says it downed 1,246 Ukrainian drones overnight,
  a near-record. (AP, CNA, Arab News)
Ticker items: Netanyahu-Eisenkot unity talks (Manila Times, ANI);
Macy's 100th parade steps off a day late (Manila Times, news roundup);
Albania protest clashes (Qatar Tribune); 14 migrants die off the Canary
Islands (dpa via Qatar Tribune) - last two are single-source chains.
"""
import math
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (250, 246, 236)   # newsprint off-white
INK = (17, 17, 17)
RED = (166, 28, 28)
BLUE = (31, 58, 147)
GOLD = (212, 175, 55)
GREEN = (27, 120, 63)
GREY = (120, 115, 100)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning a list of lines fitting max_w."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, lines, fnt, fill=INK, leading=None):
    if leading is None:
        leading = int(fnt.size * 1.25)
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def rule(draw, x0, y, x1, width=2, fill=INK):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


# ---------------------------------------------------------------- icons
def icon_oil_drop(draw, cx, cy, s):
    pts = [(cx, cy - s),
           (cx + int(0.62 * s), cy - int(0.05 * s)),
           (cx + int(0.55 * s), cy + int(0.45 * s)),
           (cx - int(0.55 * s), cy + int(0.45 * s)),
           (cx - int(0.62 * s), cy - int(0.05 * s))]
    draw.polygon(pts, fill=(20, 20, 20))
    draw.ellipse([cx - int(0.55 * s), cy + int(0.1 * s),
                  cx + int(0.55 * s), cy + int(0.62 * s)], fill=(20, 20, 20))
    draw.polygon([(cx, cy - s), (cx + int(0.28 * s), cy - int(0.35 * s)),
                  (cx, cy - int(0.05 * s)), (cx - int(0.28 * s), cy - int(0.35 * s))],
                 fill=(230, 120, 20))


def icon_drone(draw, cx, cy, s):
    arm = (90, 90, 90)
    for dx, dy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
        ex, ey = cx + dx * int(0.8 * s), cy + dy * int(0.45 * s)
        draw.line([(cx, cy), (ex, ey)], fill=arm, width=7)
        draw.ellipse([ex - int(0.34 * s), ey - 6, ex + int(0.34 * s), ey + 6],
                     fill=(60, 60, 60))
    draw.rounded_rectangle([cx - int(0.42 * s), cy - int(0.26 * s),
                            cx + int(0.42 * s), cy + int(0.26 * s)],
                           radius=10, fill=(30, 30, 30))
    draw.ellipse([cx - int(0.15 * s), cy - int(0.1 * s),
                  cx + int(0.15 * s), cy + int(0.1 * s)], fill=(180, 40, 40))


def icon_ballot(draw, cx, cy, s):
    draw.polygon([(cx - int(0.35 * s), cy - int(0.95 * s)),
                  (cx + int(0.15 * s), cy - int(0.95 * s)),
                  (cx + int(0.45 * s), cy - int(0.45 * s)),
                  (cx - int(0.05 * s), cy - int(0.45 * s))], fill=(250, 250, 250),
                 outline=INK, width=3)
    draw.line([(cx - int(0.55 * s), cy - int(0.45 * s)),
               (cx + int(0.55 * s), cy - int(0.45 * s))], fill=INK, width=6)
    draw.rounded_rectangle([cx - int(0.62 * s), cy - int(0.45 * s),
                            cx + int(0.62 * s), cy + int(0.6 * s)],
                           radius=8, fill=BLUE, outline=(20, 40, 110), width=3)
    draw.line([(cx - int(0.35 * s), cy + int(0.05 * s)),
               (cx - int(0.1 * s), cy + int(0.3 * s)),
               (cx + int(0.4 * s), cy - int(0.25 * s))],
              fill=(255, 255, 255), width=7)


def icon_atom(draw, cx, cy, s):
    # nucleus + three elliptical orbits (nuclear power)
    for ang in (0, 60, 120):
        a = math.radians(ang)
        rx, ry = int(0.95 * s), int(0.38 * s)
        pts = []
        for t in range(0, 361, 6):
            th = math.radians(t)
            x = rx * math.cos(th)
            y = ry * math.sin(th)
            px = cx + int(x * math.cos(a) - y * math.sin(a))
            py = cy + int(x * math.sin(a) + y * math.cos(a))
            pts.append((px, py))
        draw.line(pts, fill=BLUE, width=4)
    draw.ellipse([cx - int(0.2 * s), cy - int(0.2 * s),
                  cx + int(0.2 * s), cy + int(0.2 * s)], fill=RED)


def icon_blast(draw, cx, cy, s):
    # starburst (explosion)
    pts = []
    for i in range(16):
        a = math.radians(i * 22.5 - 90)
        r = s if i % 2 == 0 else int(0.45 * s)
        pts.append((cx + int(r * math.cos(a)), cy + int(r * math.sin(a))))
    draw.polygon(pts, fill=(230, 120, 20), outline=(150, 60, 10))
    draw.ellipse([cx - int(0.3 * s), cy - int(0.3 * s),
                  cx + int(0.3 * s), cy + int(0.3 * s)], fill=(60, 60, 60))


def icon_crack(draw, cx, cy, s):
    # zigzag ground crack (earthquake)
    pts = [(cx - s, cy - int(0.7 * s)), (cx - int(0.4 * s), cy - int(0.2 * s)),
           (cx - int(0.7 * s), cy + int(0.2 * s)), (cx - int(0.1 * s), cy + int(0.5 * s)),
           (cx + int(0.3 * s), cy - int(0.1 * s)), (cx + int(0.1 * s), cy + int(0.3 * s)),
           (cx + int(0.6 * s), cy + int(0.7 * s)), (cx + s, cy + int(0.3 * s))]
    draw.line(pts, fill=INK, width=7, joint="curve")
    draw.line([(cx - s, cy + int(0.9 * s)), (cx + s, cy + int(0.9 * s))],
              fill=GREY, width=4)


def icon_shield(draw, cx, cy, s):
    # shield with check (cyber defence)
    pts = [(cx, cy - s),
           (cx + int(0.75 * s), cy - int(0.6 * s)),
           (cx + int(0.75 * s), cy + int(0.1 * s)),
           (cx, cy + int(0.85 * s)),
           (cx - int(0.75 * s), cy + int(0.1 * s)),
           (cx - int(0.75 * s), cy - int(0.6 * s))]
    draw.polygon(pts, fill=BLUE, outline=(20, 40, 110))
    draw.line([(cx - int(0.35 * s), cy),
               (cx - int(0.1 * s), cy + int(0.28 * s)),
               (cx + int(0.4 * s), cy - int(0.3 * s))],
              fill=(255, 255, 255), width=7)


# ---------------------------------------------------------------- page
def story_cell(draw, x, y, w, kick, head, deck, icon, f_kick, f_h, f_b):
    """Draw one grid story; return its height."""
    d = draw
    d.text((x, y), kick, font=f_kick, fill=RED)
    tw = w - 132
    hl = wrap(d, head, f_h, tw)
    y2 = text_block(d, x, y + 30, hl, f_h, leading=32)
    bl = wrap(d, deck, f_b, tw)
    y3 = text_block(d, x, y2 + 6, bl, f_b, leading=23)
    icon(d, x + w - 64, y + 78, 46)
    return max(y3, y + 30 + len(hl) * 32 + 6 + len(bl) * 23, y + 150) - y


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # --- masthead
    f_mast = font(SERIF_B, 96)
    title = "THE WORLD"
    tw = d.textlength(title, font=f_mast)
    d.text(((W - tw) / 2, 6), title, font=f_mast, fill=INK)
    f_tag = font(SANS_B, 24)
    tag = "O N E   D A Y   ·   O N E   P A G E"
    tw = d.textlength(tag, font=f_tag)
    d.text(((W - tw) / 2, 112), tag, font=f_tag, fill=RED)
    rule(d, 24, 148, W - 24, 3)

    # --- date strip
    d.rectangle([0, 156, W, 204], fill=INK)
    f_date = font(SANS_B, 30)
    d.text((24, 164), "SUNDAY, 29 NOVEMBER 2026", font=f_date, fill=(255, 255, 255))
    f_right = font(SANS_B, 22)
    rt = "THE DAY IN FULL"
    d.text((W - 24 - d.textlength(rt, font=f_right), 170), rt,
           font=f_right, fill=GOLD)

    y = 222
    f_kick = font(SANS_B, 21)

    # --- lead story: Spain votes
    d.text((24, y), "SPAIN  ·  MADRID", font=f_kick, fill=RED)
    f_lead = font(SERIF_B, 40)
    lead_head = "Spain votes today in snap election that could end Sánchez rule"
    hl = wrap(d, lead_head, f_lead, 720)
    y = text_block(d, 24, y + 30, hl, f_lead, leading=48)
    f_deck = font(SANS, 20)
    lead_deck = ("38.7 million voters pick 350 MPs; the PP leads the polls but needs "
                 "Vox for the 176-seat majority. First results tonight.")
    y = text_block(d, 24, y + 8, wrap(d, lead_deck, f_deck, 740), f_deck, leading=26)
    icon_ballot(d, 898, 296, 76)
    y += 14
    rule(d, 24, y, W - 24, 3)
    y += 16

    # --- 2x2 story grid
    f_h = font(SERIF_B, 27)
    f_b = font(SANS, 18)
    stories = [
        ("TAIWAN  ·  TAIPEI", "Taiwan votes yes to nuclear power",
         "DPP doubles to 10, KMT keeps 11; nuclear vote passes 62%.",
         icon_atom),
        ("AFGHANISTAN  ·  ASADABAD", "Blast beside Afghan school kills 10",
         "10 killed, 110 wounded, mostly children; a mining depot blast.",
         icon_blast),
        ("UNITED STATES  ·  LOS ANGELES", "LA's biggest quake since 2014",
         "Magnitude 5.0 off Manhattan Beach; 40+ aftershocks, no major "
         "damage.",
         icon_crack),
        ("UNITED KINGDOM  ·  LONDON", "UK pensions hit by cyberattack",
         "DWP portals offline after Thursday's breach; payments continue.",
         icon_shield),
    ]
    cw = 488
    for row in range(2):
        hs = []
        for col in range(2):
            i = row * 2 + col
            kick, head, deck, icon = stories[i]
            x = 24 + col * cw
            hs.append(story_cell(d, x, y, cw, kick, head, deck, icon,
                                 f_kick, f_h, f_b))
        d.line([(24 + cw - 12, y + 4), (24 + cw - 12, y + max(hs) - 8)],
               fill=GREY, width=1)
        y += max(hs) + 10
        if row == 0:
            rule(d, 24, y, W - 24, 1, GREY)
            y += 12

    # --- mini stories: Falklands ruling + Ukraine drones
    rule(d, 24, y, W - 24, 3)
    y += 12
    f_mh = font(SERIF_B, 23)
    f_mb = font(SANS, 17)
    minis = [
        ("ARGENTINA  ·  THE HAGUE", "Falklands oil drilling approved",
         "ITLOS votes 18–3 against Argentina's bid to halt the Sea Lion "
         "project.", icon_oil_drop),
        ("UKRAINE  ·  KYIV", "Drone war kills 10 in Ukraine",
         "Russia says it downed 1,246 Ukrainian drones overnight, a "
         "near-record.", icon_drone),
    ]
    mh = 0
    for i, (kick, head, deck, icon) in enumerate(minis):
        x = 24 + i * 500
        d.text((x, y), kick, font=f_kick, fill=RED)
        d.text((x, y + 30), head, font=f_mh, fill=INK)
        y2 = text_block(d, x, y + 62,
                        wrap(d, deck, f_mb, 400), f_mb, leading=21)
        icon(d, x + 448, y + 52, 40)
        mh = max(mh, y2 - y)
        if i == 0:
            d.line([(x + 488, y + 4), (x + 488, y + 108)], fill=GREY, width=1)
    y += mh + 12

    # --- ticker (black band to the bottom edge)
    print("y before ticker:", y, "page height:", H)
    d.rectangle([0, y, W, H], fill=INK)
    f_tick = font(SANS_B, 20)
    d.text((24, y + 10), "ALSO ON SUNDAY:", font=f_tick, fill=GOLD)
    f_t = font(SANS, 18)
    tick = ("Netanyahu and Eisenkot open unity talks in Israel  ·  "
            "Macy's 100th parade steps off a day late after the storm  ·  "
            "Thousands clash with police at Albania protest  ·  "
            "14 migrants die reaching the Canary Islands")
    text_block(d, 24, y + 36, wrap(d, tick, f_t, W - 48), f_t,
               fill=(255, 255, 255), leading=22)
    print("final content bottom:", y, "page height:", H)
    return img


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    im = main()
    im.save(out, "PNG", optimize=True)
    print(out, im.size)
