#!/usr/bin/env python3
"""Draw the 26 November 2026 full-day news front page (v2).

Deterministic: fixed story data from NOTES.md, fixed coordinates,
no clock, no randomness, no network. Writes poster.png beside this
file. Cutoff 14:30 UTC: closing figures replace morning snapshots,
tonight's fixtures are labelled as tonight with no scores claimed.
"""

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SIZE = 1024
OUT = Path(__file__).resolve().with_name("poster.png")

CREAM = (244, 239, 227)
PAPER = (251, 248, 240)
INK = (20, 33, 61)
NAVY = (16, 42, 78)
RED = (178, 43, 43)
TEAL = (18, 116, 118)
GOLD = (201, 154, 52)
SKY = (154, 197, 214)
MUTED = (91, 101, 117)
LINE = (205, 196, 178)
WHITE = (255, 255, 255)
PURPLE = (96, 74, 140)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def fnt(path, size):
    return ImageFont.truetype(path, size)


MAST = fnt(SERIF, 57)
SUB = fnt(SANSB, 18)
KICK = fnt(SANSB, 12)
BADGE = fnt(SANSB, 15)
NUMV = fnt(SANSB, 24)
NUML = fnt(SANSB, 10)
REG = fnt(SANSB, 13)
HSUB = fnt(SANS, 15)
CSUB = fnt(SANS, 13)
PTITLE = fnt(SANSB, 15)
TINY = fnt(SANS, 11)
TINYB = fnt(SANSB, 11)
MKT = fnt(SANSB, 15)


def tw(d, text, font):
    b = d.textbbox((0, 0), text, font=font)
    return b[2] - b[0]


def centered(d, cx, y, text, font, fill):
    d.text((cx - tw(d, text, font) / 2, y), text, font=font, fill=fill)


def wrapped(d, x, y, text, font, fill, max_w, leading=3, max_lines=2):
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if tw(d, trial, font) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    for line in lines[:max_lines]:
        d.text((x, y), line, font=font, fill=fill)
        y += font.size + leading
    return y


def panel(d, box, fill=PAPER, outline=INK, width=2):
    d.rounded_rectangle(box, radius=10, fill=fill, outline=outline, width=width)


def chip(d, x, y, text, fill):
    w = tw(d, text, KICK) + 18
    d.rounded_rectangle((x, y, x + w, y + 24), radius=6, fill=fill)
    d.text((x + 9, y + 5), text, font=KICK, fill=WHITE)


def header(d):
    d.rectangle((0, 0, SIZE, SIZE), fill=CREAM)
    d.rectangle((14, 14, SIZE - 14, SIZE - 14), outline=INK, width=3)
    d.line((28, 104, SIZE - 28, 104), fill=RED, width=4)
    d.text((30, 28), "WORLD NEWS - ONE DAY", font=KICK, fill=RED)
    d.text((30, 46), "FULL-DAY EDITION", font=KICK, fill=NAVY)
    centered(d, SIZE / 2, 20, "THE DAY IN FULL", MAST, INK)
    centered(d, SIZE / 2, 78, "Thursday 26 November 2026 - verified to 14:30 UTC", SUB, INK)
    d.rounded_rectangle((856, 30, 994, 66), radius=8, fill=RED)
    centered(d, 925, 39, "26 STORIES", BADGE, WHITE)


def number_strip(d):
    box = (28, 114, 996, 168)
    d.rounded_rectangle(box, radius=8, fill=NAVY)
    stats = [
        ("3.25%", "BANK OF KOREA RATE"),
        ("+0.3%", "KOSPI CLOSE"),
        ("+0.9%", "NIKKEI CLOSE"),
        ("337", "US FLIGHTS CANCELLED"),
        ("EUR 45BN", "UKRAINE LOAN DEBATED"),
        ("168", "TAI PO REMEMBERED"),
    ]
    cell = (box[2] - box[0]) / len(stats)
    for i, (value, label) in enumerate(stats):
        x = box[0] + i * cell
        if i:
            d.line((x, box[1] + 8, x, box[3] - 8), fill=(80, 105, 145), width=2)
        centered(d, x + cell / 2, box[1] + 5, value, NUMV, WHITE)
        lf = NUML if tw(d, label, NUML) <= cell - 8 else fnt(SANSB, 8)
        centered(d, x + cell / 2, box[1] + 36, label, lf, (205, 220, 240))


def region_bar(d):
    regions = [
        ("ASIA-PACIFIC 13", TEAL),
        ("EUROPE 5", NAVY),
        ("AMERICAS 4", RED),
        ("MIDDLE EAST 1", PURPLE),
        ("GLOBAL MKTS 3", GOLD),
    ]
    x, y = 28, 176
    w = 968 / len(regions)
    for label, color in regions:
        d.rectangle((x, y, x + w - 4, y + 28), fill=color)
        centered(d, x + (w - 4) / 2, y + 6, label, REG, WHITE)
        x += w


def hero_korea(d):
    box = (28, 212, 528, 500)
    panel(d, box, fill=(24, 52, 92))
    x1, y1, x2, y2 = box
    bx = x1 + 36
    d.polygon([(bx, y1 + 52), (bx + 150, y1 + 22), (bx + 300, y1 + 52)], fill=(225, 230, 235))
    for i in range(5):
        cx = bx + 18 + i * 58
        d.rectangle((cx, y1 + 58, cx + 22, y1 + 132), fill=(225, 230, 235))
    d.rectangle((bx - 6, y1 + 132, bx + 306, y1 + 146), fill=(225, 230, 235))
    centered(d, bx + 150, y1 + 150, "BANK OF KOREA", fnt(SANSB, 13), WHITE)
    # intraday line: strong open, faded close
    pts = [(x1 + 360, y1 + 138), (x1 + 392, y1 + 84), (x1 + 424, y1 + 70), (x1 + 462, y1 + 104)]
    d.line(pts, fill=(120, 220, 150), width=6)
    for px, py in pts:
        d.ellipse((px - 6, py - 6, px + 6, py + 6), fill=WHITE, outline=(120, 220, 150), width=3)
    d.text((x1 + 344, y1 + 150), "+2% -> +0.3% close", font=fnt(SANSB, 13), fill=WHITE)
    chip(d, x1 + 14, y1 + 14, "1-4  ASIA-PACIFIC", TEAL)
    d.rectangle((x1 + 2, y2 - 96, x2 - 2, y2 - 2), fill=PAPER)
    d.text((x1 + 16, y2 - 88), "KOREA HIKES, ASIA CLOSES HIGHER", font=fnt(SERIF, 20), fill=INK)
    wrapped(d, x1 + 16, y2 - 52, "Rate 3.25%, forecasts raised; Kospi +0.3%, Nikkei +0.9% at close.", HSUB, MUTED, 468)


def hero_eu(d):
    box = (544, 212, 996, 500)
    panel(d, box, fill=(30, 44, 84))
    x1, y1, x2, y2 = box
    cx, cy = x1 + 150, y1 + 96
    for i in range(12):
        ang = 2 * math.pi * i / 12
        sx, sy = cx + 56 * math.cos(ang), cy + 56 * math.sin(ang)
        d.ellipse((sx - 8, sy - 8, sx + 8, sy + 8), fill=GOLD)
    # two budget blocks facing off across a gap
    d.rectangle((x1 + 268, y1 + 66, x1 + 330, y1 + 130), fill=(225, 230, 235))
    d.rectangle((x1 + 356, y1 + 66, x1 + 418, y1 + 130), fill=(225, 230, 235))
    d.text((x1 + 276, y1 + 88), "27", font=fnt(SANSB, 20), fill=NAVY)
    d.text((x1 + 364, y1 + 88), "EUR", font=fnt(SANSB, 14), fill=NAVY)
    d.line((x1 + 343, y1 + 58, x1 + 343, y1 + 138), fill=RED, width=5)
    d.text((x1 + 292, y1 + 150), "NO DEAL YET", font=fnt(SANSB, 15), fill=WHITE)
    centered(d, cx, y1 + 162, "BRUSSELS", fnt(SANSB, 13), WHITE)
    chip(d, x1 + 14, y1 + 14, "13-14  EUROPE", NAVY)
    d.rectangle((x1 + 2, y2 - 96, x2 - 2, y2 - 2), fill=PAPER)
    d.text((x1 + 16, y2 - 88), "EU DIVIDED ON BUDGET + UKRAINE", font=fnt(SERIF, 19), fill=INK)
    wrapped(d, x1 + 16, y2 - 52, "EUR 1.58tn budget wrestled over; EUR 45bn Ukraine loan not agreed.", HSUB, MUTED, 420)


def card_base(d, box, label, color):
    panel(d, box, fill=PAPER)
    chip(d, box[0] + 10, box[1] + 10, label, color)


def card_hongkong(d):
    box = (28, 512, 340, 654)
    card_base(d, box, "10-11  ASIA-PACIFIC", TEAL)
    x1, y1, x2, y2 = box
    for i, tx in enumerate([x1 + 30, x1 + 96, x1 + 162, x1 + 228]):
        dark = i == 1
        d.rectangle((tx, y1 + 40, tx + 52, y1 + 84), fill=(70, 74, 88) if dark else (110, 118, 138), outline=INK, width=2)
        for r in range(2):
            for c in range(2):
                lit = (r + c + i) % 2 == 0 and not dark
                d.rectangle((tx + 8 + c * 22, y1 + 48 + r * 18, tx + 20 + c * 22, y1 + 60 + r * 18), fill=(250, 215, 130) if lit else (52, 58, 74))
    d.text((x1 + 14, y1 + 86), "TAI PO: FLOWERS, PRAYERS", font=fnt(SERIF, 16), fill=INK)
    wrapped(d, x1 + 14, y1 + 110, "168 remembered Thursday; memorials held, no official event.", CSUB, MUTED, 284)


def card_storm(d):
    box = (356, 512, 668, 654)
    card_base(d, box, "18-20  AMERICAS", RED)
    x1, y1, x2, y2 = box
    # plane silhouette
    d.polygon([(x1 + 40, y1 + 62), (x1 + 130, y1 + 50), (x1 + 150, y1 + 58), (x1 + 70, y1 + 74)], fill=NAVY)
    d.polygon([(x1 + 92, y1 + 56), (x1 + 112, y1 + 38), (x1 + 124, y1 + 38), (x1 + 112, y1 + 58)], fill=NAVY)
    d.line((x1 + 36, y1 + 82, x1 + 150, y1 + 82), fill=RED, width=5)
    for i in range(3):
        sx = x1 + 180 + i * 40
        d.line((sx, y1 + 40, sx - 12, y1 + 78), fill=SKY, width=5)
    d.text((x1 + 14, y1 + 86), "NOR'EASTER: 337 CANCELLED", font=fnt(SERIF, 16), fill=INK)
    wrapped(d, x1 + 14, y1 + 110, "Thanksgiving storm hits Northeast; waivers at 9 airports.", CSUB, MUTED, 284)


def card_tonight(d):
    box = (684, 512, 996, 654)
    card_base(d, box, "15-17,21  TONIGHT", TEAL)
    x1, y1, x2, y2 = box
    bx, by = x1 + 18, y1 + 38
    for r in range(3):
        for c in range(4):
            d.rectangle((bx + c * 16, by + r * 16, bx + c * 16 + 16, by + r * 16 + 16), fill=INK if (r + c) % 2 else PAPER, outline=INK)
    d.ellipse((x1 + 120, y1 + 40, x1 + 164, y1 + 84), fill=WHITE, outline=INK, width=3)
    d.polygon([(x1 + 142, y1 + 52), (x1 + 152, y1 + 62), (x1 + 142, y1 + 72), (x1 + 132, y1 + 62)], fill=INK)
    d.text((x1 + 178, y1 + 48), "CHESS LIVE", font=fnt(SANSB, 14), fill=RED)
    d.text((x1 + 14, y1 + 86), "GAME 3 LIVE + 36 TONIGHT", font=fnt(SERIF, 15), fill=INK)
    wrapped(d, x1 + 14, y1 + 110, "Chess in progress; Europa, Conference League + NFL tonight.", CSUB, MUTED, 284)


def timeline(d):
    box = (28, 664, 996, 728)
    panel(d, box, fill=PAPER)
    x1, y1, x2, y2 = box
    d.text((x1 + 14, y1 + 24), "TODAY UTC", font=PTITLE, fill=INK)
    line_y = y1 + 38
    start_x, end_x = x1 + 150, x2 - 45
    d.line((start_x, line_y, end_x, line_y), fill=INK, width=3)
    events = [
        (1.27, "01:16 BoK hike", True, "done"),
        (6.5, "06:30 Asia closes", False, "done"),
        (7.25, "07:15 EU arrivals", True, "done"),
        (11.67, "11:40 337 cancelled", False, "done"),
        (14.0, "14:00 chess G3 live", True, "live"),
        (17.75, "17:45 Europa", False, "tonight"),
    ]
    for hour, label, above, state in events:
        x = start_x + (hour / 20.0) * (end_x - start_x)
        if state == "done":
            d.ellipse((x - 7, line_y - 7, x + 7, line_y + 7), fill=RED, outline=WHITE, width=2)
        elif state == "live":
            d.ellipse((x - 7, line_y - 7, x + 7, line_y + 7), fill=GOLD, outline=WHITE, width=2)
        else:
            d.ellipse((x - 7, line_y - 7, x + 7, line_y + 7), outline=RED, width=3, fill=PAPER)
        lw = tw(d, label, TINYB)
        lx = min(max(x - lw / 2, x1 + 145), x2 - lw - 8)
        d.text((lx, y1 + 6 if above else y1 + 48), label, font=TINYB, fill=INK)


def markets(d):
    box = (28, 736, 996, 784)
    d.rounded_rectangle(box, radius=8, fill=INK)
    x1, y1, x2, y2 = box
    d.text((x1 + 16, y1 + 13), "MARKETS", font=PTITLE, fill=GOLD)
    d.text((x1 + 118, y1 + 7), "26 Nov closes: Kospi +0.3%  -  Nikkei +0.9%  -  Hang Seng +1.9%  -  Sensex +0.46%", font=MKT, fill=WHITE)
    d.text((x1 + 118, y1 + 28), "25 Nov close (labelled): Dow +0.33%  -  S&P 500 -0.25%  -  Nasdaq -0.62%", font=MKT, fill=(205, 220, 240))


def pin(d, x, y, number, color=RED):
    d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=color, outline=WHITE, width=2)
    label = str(number)
    font = fnt(SANSB, 9 if len(label) > 1 else 10)
    d.text((x - tw(d, label, font) / 2, y - 6), label, font=font, fill=WHITE)


def map_box(d):
    box = (28, 792, 328, 1000)
    panel(d, box, fill=(231, 240, 243))
    x1, y1, x2, y2 = box
    d.text((x1 + 14, y1 + 10), "MAP PINS", font=PTITLE, fill=INK)
    land = (222, 205, 164)
    d.polygon([(x1 + 28, y1 + 58), (x1 + 86, y1 + 42), (x1 + 112, y1 + 66), (x1 + 88, y1 + 96), (x1 + 48, y1 + 92)], fill=land, outline=MUTED)
    d.polygon([(x1 + 82, y1 + 104), (x1 + 112, y1 + 108), (x1 + 102, y1 + 150), (x1 + 78, y1 + 138)], fill=land, outline=MUTED)
    d.polygon([(x1 + 142, y1 + 52), (x1 + 176, y1 + 44), (x1 + 190, y1 + 66), (x1 + 160, y1 + 78), (x1 + 140, y1 + 68)], fill=land, outline=MUTED)
    d.polygon([(x1 + 154, y1 + 86), (x1 + 190, y1 + 82), (x1 + 198, y1 + 126), (x1 + 172, y1 + 150), (x1 + 150, y1 + 120)], fill=land, outline=MUTED)
    d.polygon([(x1 + 190, y1 + 48), (x1 + 268, y1 + 42), (x1 + 282, y1 + 76), (x1 + 238, y1 + 104), (x1 + 202, y1 + 82)], fill=land, outline=MUTED)
    d.polygon([(x1 + 244, y1 + 132), (x1 + 282, y1 + 128), (x1 + 288, y1 + 152), (x1 + 250, y1 + 158)], fill=land, outline=MUTED)
    pin(d, x1 + 72, y1 + 70, 19, NAVY)
    pin(d, x1 + 158, y1 + 58, 13, NAVY)
    pin(d, x1 + 208, y1 + 78, 1, TEAL)
    pin(d, x1 + 238, y1 + 94, 10, TEAL)
    pin(d, x1 + 232, y1 + 112, 7, TEAL)
    pin(d, x1 + 260, y1 + 150, 9, TEAL)
    pin(d, x1 + 184, y1 + 100, 22, PURPLE)
    d.text((x1 + 14, y2 - 24), "Pins keyed to story numbers.", font=TINY, fill=MUTED)


def also_box(d):
    box = (344, 792, 734, 1000)
    panel(d, box, fill=PAPER)
    x1, y1, x2, y2 = box
    d.text((x1 + 14, y1 + 10), "ALSO TODAY", font=PTITLE, fill=INK)
    left = [
        "5 Kioxia +12.6% Nvidia deal",
        "9 Australia capex +12.2%",
        "12 India Constitution Day",
        "22 Gaza Shati: 3 killed*",
        "25 Rupee 92.45 close",
        "26 Kosdaq +0.8% close",
    ]
    right = [
        "15 Chess G3 in progress",
        "16-17 36 Euro matches tonight",
        "21 NFL tripleheader tonight",
        "23 Oil WTI $84, Brent $95",
        "24 S&P futures +0.5% (Asia)",
        "* medics say; attributed",
    ]
    y = y1 + 36
    for item in left:
        d.text((x1 + 14, y), item, font=TINY, fill=INK)
        y += 14
    y = y1 + 36
    for item in right:
        d.text((x1 + 202, y), item, font=TINY, fill=INK)
        y += 14
    d.line((x1 + 192, y1 + 36, x1 + 192, y2 - 14), fill=LINE, width=2)
    d.text((x1 + 14, y2 - 40), "Africa: no 26 Nov story verified by cutoff.", font=TINYB, fill=RED)


def date_check(d):
    box = (750, 792, 996, 1000)
    panel(d, box, fill=(255, 248, 230), outline=RED)
    x1, y1, x2, y2 = box
    d.text((x1 + 14, y1 + 10), "DATE CHECK", font=PTITLE, fill=RED)
    items = [
        "All counted stories: 26 Nov, by 14:30 UTC.",
        "Early +2% Asia snapshots replaced by closes.",
        "Gaza Tuffah, Sudan strikes: 25 Nov - out.",
        "Kyiv strikes late 25 Nov - excluded.",
        "Chess Game 2 draw: 25 Nov - excluded.",
        "Tonight scores: none claimed.",
    ]
    y = y1 + 34
    for item in items:
        d.ellipse((x1 + 14, y + 5, x1 + 20, y + 11), fill=RED)
        y = wrapped(d, x1 + 26, y, item, TINY, INK, 204, leading=1)
        y += 3


def main():
    img = Image.new("RGB", (SIZE, SIZE), CREAM)
    d = ImageDraw.Draw(img)
    header(d)
    number_strip(d)
    region_bar(d)
    hero_korea(d)
    hero_eu(d)
    card_hongkong(d)
    card_storm(d)
    card_tonight(d)
    timeline(d)
    markets(d)
    map_box(d)
    also_box(d)
    date_check(d)
    img.save(OUT, format="PNG", optimize=True)


if __name__ == "__main__":
    main()
