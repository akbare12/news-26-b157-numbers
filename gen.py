#!/usr/bin/env python3
"""Render the news-image-20261126 entry for account b157 (layout V153).

V153 layout (new in this loop, unlike V1-V152): masthead, then the Macy's
hero as one full-width banner (art left, text right), then the Hormuz and
tariff heroes side by side underneath it, then 10 cards in 2 rows of 5,
then the world map on the left with the ALSO list on the right, then the
DATE CHECK strip near the bottom, then a timeline strip, then the footer.
Putting DATE CHECK at the bottom instead of under the masthead is the
clearest break from every earlier variant in this loop.

REVISION V153r1 (27 Nov, reviser session): (1) balloon_art clouds were
drawn at absolute coordinates and landed as three white ovals over the
masthead title -- they are now offset by the art box origin, asserted
inside the art box, and the masthead title is redrawn after all hero
art so text is always on top; assert A0 checks the title ink against
every art box with no exception. (2) The ALSO item "NATO sends AWACS
to watch Polish airspace" is removed (a 23 Nov decision, not 26 Nov
news) and replaced by "Gold $3,572/oz, down 0.2% on Thursday [C]"
(kanon Hero 3 market data); AWACS is now a banned phrase.

Content: 50 stories (3 heroes + 10 cards + 37 ALSO items), 10 regions.
All facts are from the 26 Nov 2026 canon; every ALSO item carries a
literal [C]/[R]/[CL] tag, and every ALSO item about a 25 Nov event
carries [CL] plus the literal text "25 Nov".

Run:  python3 gen.py   -> writes entry.png (1024x1024, <= 1 MiB).
Every text string is measured with PIL before it is drawn; the asserts
at the end of render() fail the build instead of shipping a clipped,
overlapping or misplaced label. See ASSERTIONS in render().
"""
import hashlib
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 12
CW = W - 2 * MARGIN  # 1000 usable width

PAPER = (251, 247, 236, 255)
INK = (20, 20, 20, 255)
NAVY = (15, 32, 64, 255)
NAVY2 = (27, 51, 96, 255)
RED = (178, 34, 34, 255)
GOLD = (176, 132, 24, 255)
GOLD_BG = (240, 222, 168, 255)
SLATE = (84, 96, 110, 255)
LINE = (180, 172, 150, 255)
SEA = (168, 200, 222, 255)
LAND = (232, 214, 165, 255)
LAND_EDGE = (160, 140, 100, 255)
GREEN = (24, 120, 70, 255)

FD = "/usr/share/fonts/truetype/dejavu"


def F(bold, size):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(os.path.join(FD, name), size)


# ---------------------------------------------------------------- data
# Heroes: (kicker, headline, deck lines, why lines, stat line, tag)
HERO1 = ("NEW YORK  [C]", "MACY'S 100TH PARADE GROUNDED BY STORM",
         ["Thanksgiving parade postponed for the first time ever over weather;",
          "gusts hit 60 mph. Philadelphia's parade was cancelled too."],
         ["America's most iconic Thanksgiving parade moves to Saturday,",
          "and balloon safety rules face a rethink."],
         "100TH EDITION  \u00b7  GUSTS 60 MPH  \u00b7  SAT 28 NOV 08:30 ET")
HERO2 = ("STRAIT OF HORMUZ  [CL]", "IRGC CLAIMS TWO TANKERS HIT BY MINES",
         ["Iran claims two tankers hit by mines in the Strait of Hormuz."],
         ["The claim widens the Iran war to the world's key oil",
          "chokepoint; Brent rose to $93.8 a barrel."],
         "2M BARRELS  \u00b7  BRENT $93.8 (+0.9%)")
HERO3 = ("GLOBAL MARKETS  [C]", "TRUMP TARIFFS: MARKETS REBOUND",
         ["Global stocks rally as the new tariff salvo looks milder than feared."],
         ["The rebound caps a feared trade shock as Europe",
          "gains and Wall Street futures rise."],
         "14 PARTNERS  \u00b7  20% CHINA  \u00b7  STOXX +1.6%")

# Cards: (kicker, headline, deck, stat, art kind)
CARDS = [
    ("GAZA  [C]", "GAZA: HAMAS OFFICIAL KILLED IN STRIKE",
     "Hamas education deputy killed.", "9 KILLED  \u00b7  3RD NIGHT OF STRIKES", "gaza"),
    ("KYIV  [C]", "KYIV MALL HIT BY BALLISTIC MISSILE",
     "Mall hit in Desnianskyi district.", "7 HURT  \u00b7  113 DRONES", "kyiv"),
    ("BOGOR  [C]", "BOGOR MINE FLOOD: 13 DEAD, 13 MISSING",
     "Illegal gold mine floods in rain.", "13 DEAD  \u00b7  13 MISSING", "bogor"),
    ("JERUSALEM  [R]", "NETANYAHU JUDGE URGES BRIBERY CHARGE DROPPED",
     "Judge urges bribery charge dropped.", "CASE 4000  \u00b7  BRIBERY COUNT", "court"),
    ("PYONGYANG  [R]", "KIM TOURS NUCLEAR PLANT, URGES TACTICAL ARMS",
     "Kim tours nuclear-material plant.", "TACTICAL NUKES PUSH", "korea"),
    ("WASHINGTON  [C]", "SPACEX WINS APPROVAL FOR 1M SATELLITES",
     "FCC approves orbital data centres.", "1M SATELLITES  \u00b7  25 NOV", "space"),
    ("LONDON  [C]", "UK NET MIGRATION FALLS TO 77,000",
     "Lowest net migration since 1997.", "77,000  \u00b7  LOWEST SINCE 1997", "uk"),
    ("MOSCOW  [C]", "RUSSIA APPROVES RECORD MILITARY BUDGET",
     "Record post-Soviet defence budget.", "RECORD POST-SOVIET BUDGET", "moscow"),
    ("BANGKOK  [C]", "BANGKOK OIL DEPOT BLAST HURTS 7",
     "Depot blast; fire out in 30 min.", "7 HURT  \u00b7  FIRE OUT IN ~30 MIN", "bangkok"),
    ("COLOGNE  [C]", "GERMANY HOLDS 2 OVER SYNAGOGUE PLOT",
     "Iraqi suspects held in two cities.", "2 HELD  \u00b7  COLOGNE + HEIDELBERG", "germany"),
]

# ALSO: 37 items, each a distinct story, each with a literal [C]/[R]/[CL].
# Items about 25 Nov events carry [CL] and the literal text "25 Nov".
ALSO = [
    "Eisenkot seals first Israel coalition deal [C]",
    "Merz warns Russia's aims go beyond Ukraine [R]",
    "UK airbases on alert over drone threat [R]",
    "Norse Atlantic halts flights; bankruptcy warning [C]",
    "Poundland in administration; 11,000 jobs at risk [C]",
    "Malaysia sues Google for $146m [C]",
    "Kenya court halts US-backed Ebola facility [C]",
    "Zelensky declines Belarus flight offer to Moscow [R]",
    "Kushner calls Putin \u201cgrandmaster of politics\u201d [C]",
    "Estonia decides to close its border [C]",
    "Copernicus confirms longest stretch above 2\u00b0C [C]",
    "Nvidia halts AI server shipments to 4 countries [R]",
    "US Bitcoin ETFs see record $4.94bn November outflows [C]",
    "Bank of Korea raises rate 0.25pp to 3.25% [C]",
    "ECB picks De Cos as its next chief [C]",
    "Guinea-Bissau delays election to 2028 [C]",
    "Gold $3,572/oz, down 0.2% on Thursday [C]",
    "Diesel tanker sinks off Ibiza; 1 dead [C]",
    "Spain heads to the polls in election on 29 Nov [C]",
    "Bears beat Lions 39-35 [C]",
    "Eagles edge Cowboys 39-38 [C]",
    "Bills beat Chiefs 13-10 [C]",
    "Andy Taylor dies aged 65 [C]",
    "Steelers release Aaron Rodgers [C]",
    "Musk promises 2 SpaceX shares per child [CL]",
    "Ebola in Congo: 12,021 cases, 5,904 dead [C]",
    "S&P warns Nvidia board over governance [R]",
    "Ukraine hits Savasleyka base; 5 jets damaged [R]",
    "18 wounded in Kryvyi Rih strike [C]",
    "Couple aged 37 and 38 killed in Kharkiv flat [C]",
    "Cargo ship near Odesa reportedly hit [R]",
    "Subkhankulovo pump station burns 1,300 km away [R]",
    "UKMTO: blast 50 nm west of Dubai; crew safe [C]",
    "UKMTO: tanker hit 18 nm east of Khasab, 25 Nov [CL]",
    "4 drones downed over Ras Tanura, 25 Nov [CL]",
    "Mohammad Abuelouf killed in Gaza, 25 Nov [CL]",
    "Saudi downs 2 missiles bound for Riyadh, 25 Nov [CL]",
]

DATECHECK_HEAD = "DATE CHECK  \u2014  NOT 26 NOVEMBER (LEFT OUT ON PURPOSE)"
DATECHECK = [
    "COP31 failed 22 Nov  \u00b7  Shenzhou-24 launched 25 Nov  \u00b7  Cairo tanker blast, 31 dead, 25 Nov",
    "Cartagena hostages freed 25 Nov  \u00b7  Australia\u2013Solomon pact 25 Nov  \u00b7  UK energy cap +26% 25 Nov  \u00b7  Huawei convicted 24 Nov",
]

# Timeline: labels unique, every item <= 28 chars.
TIMELINE = [
    ("OVERNIGHT", "Kyiv mall hit"),
    ("MORNING", "Hormuz mine claim"),
    ("MIDDAY", "Markets rebound"),
    ("AFTERNOON", "UK migration falls"),
    ("EVENING", "Bangkok depot blast"),
    ("TONIGHT", "Parade moves to Sat"),
]

# Map pins: (label, lon, lat, nudge_dx, nudge_dy) in pixels. Nudges keep
# the three US east-coast dots and the four Europe dots from colliding;
# a thin leader line joins each nudged dot to its true projected point.
PINS = [
    ("NEW YORK", -74.0, 40.7, 0, -13),
    ("PHILADELPHIA", -75.2, 40.0, -18, -6),
    ("WASHINGTON", -77.0, 38.9, -8, 7),
    ("LONDON", -0.1, 51.5, -6, -3),
    ("COLOGNE", 7.0, 50.9, 0, 5),
    ("KYIV", 30.5, 50.4, 0, 2),
    ("MOSCOW", 37.6, 55.8, 2, -2),
    ("GAZA", 35.2, 31.8, 3, 0),
    ("RIYADH", 46.7, 24.7, -6, 5),
    ("HORMUZ", 56.3, 26.2, 0, 2),
    ("BANGKOK", 100.5, 13.8, 1, -2),
    ("BOGOR", 106.8, -6.6, 0, 0),
]

# ---------------------------------------------------------------- helpers
TEXT_BOXES = []   # (bbox, label) for every drawn text run, ink bbox
ART_BOXES = []    # (bbox, label) for every art region


def wrap(draw, text, font, maxw):
    """Greedy word wrap by pixel width; returns a list of lines."""
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=font) <= maxw:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text(draw, xy, s, font, fill, box, label):
    """Draw one line and register its ink bbox; it must fit inside box."""
    bbox = draw.textbbox(xy, s, font=font)
    TEXT_BOXES.append((bbox, label))
    assert bbox[0] >= box[0] + 2 and bbox[1] >= box[1] + 2, \
        "%s: text escapes top/left of %s: %s vs %s" % (label, box, bbox, box)
    assert bbox[2] <= box[2] - 2 and bbox[3] <= box[3] - 2, \
        "%s: text escapes bottom/right of %s: %s vs %s" % (label, box, bbox, box)
    draw.text(xy, s, font=font, fill=fill)
    return bbox


def fit_check(draw, s, font, maxw, label):
    w = draw.textlength(s, font=font)
    assert w <= maxw, "%s too wide: %.1f > %.1f : %r" % (label, w, maxw, s)
    return w


def overlaps(a, b):
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])


# ---------------------------------------------------------------- map data
# Coarse but recognisable continent outlines, in (lon, lat).
NORTH_AMERICA = [(-168, 66), (-158, 58), (-140, 60), (-130, 54), (-125, 49),
                 (-124, 42), (-120, 34), (-114, 29), (-110, 24), (-105, 20),
                 (-97, 16), (-92, 14), (-86, 12), (-83, 9), (-79, 9),
                 (-80, 15), (-84, 20), (-87, 21), (-90, 21), (-91, 19),
                 (-97, 26), (-93, 30), (-89, 30), (-84, 30), (-81, 25),
                 (-80, 32), (-76, 35), (-74, 40), (-70, 42), (-68, 45),
                 (-65, 44), (-60, 47), (-55, 52), (-60, 55), (-65, 60),
                 (-68, 58), (-75, 62), (-80, 66), (-85, 66), (-90, 68),
                 (-95, 69), (-110, 68), (-125, 70), (-140, 70), (-155, 71),
                 (-165, 68)]
SOUTH_AMERICA = [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12),
                 (-72, -18), (-70, -23), (-70, -30), (-72, -37), (-73, -44),
                 (-74, -50), (-70, -54), (-66, -55), (-68, -50), (-65, -45),
                 (-62, -41), (-58, -35), (-52, -32), (-48, -28), (-41, -23),
                 (-38, -17), (-35, -9), (-35, -6), (-40, -3), (-44, -2),
                 (-50, 0), (-53, 4), (-58, 6), (-62, 9), (-68, 11),
                 (-72, 12), (-75, 10)]
AFRICA = [(-17, 15), (-17, 21), (-15, 27), (-10, 31), (-5, 35), (0, 36),
          (10, 37), (11, 34), (20, 32), (30, 31), (32, 31), (34, 28),
          (36, 22), (38, 18), (40, 15), (43, 12), (48, 11), (51, 10),
          (46, 5), (42, 0), (40, -5), (40, -10), (36, -18), (32, -26),
          (28, -33), (20, -35), (16, -29), (12, -18), (13, -12), (12, -6),
          (9, -1), (9, 4), (-8, 4), (-13, 8), (-17, 12)]
EURASIA = [(-10, 36), (-9, 38), (-9, 43), (-2, 44), (-1, 46), (-4, 48),
           (-2, 50), (0, 51), (3, 53), (8, 54), (8, 57), (10, 59),
           (5, 60), (5, 62), (10, 64), (12, 66), (18, 69), (25, 71),
           (30, 70), (35, 68), (40, 68), (45, 68), (50, 69), (55, 68),
           (60, 69), (65, 69), (70, 72), (75, 73), (80, 73), (85, 74),
           (90, 75), (100, 76), (110, 74), (120, 73), (130, 72), (140, 72),
           (150, 70), (158, 69), (162, 66), (170, 66), (178, 65), (178, 62),
           (170, 60), (162, 60), (158, 58), (162, 56), (156, 52), (150, 59),
           (142, 54), (142, 50), (140, 46), (135, 43), (130, 42), (127, 40),
           (126, 38), (122, 38), (120, 34), (122, 30), (120, 27), (118, 25),
           (112, 22), (108, 20), (105, 18), (105, 15), (100, 14), (100, 10),
           (98, 8), (100, 6), (103, 2), (104, 1), (100, 3), (98, 6),
           (97, 10), (94, 16), (92, 21), (89, 22), (86, 20), (82, 17),
           (80, 13), (77, 8), (75, 12), (72, 20), (70, 22), (66, 25),
           (62, 25), (58, 26), (56, 27), (54, 26), (52, 25), (50, 26),
           (50, 29), (48, 30), (48, 29), (44, 29), (42, 28), (40, 28),
           (39, 24), (39, 21), (38, 20), (35, 20), (35, 18), (34, 16),
           (35, 13), (38, 12), (40, 10), (43, 11), (45, 12), (48, 14),
           (50, 16), (52, 15), (55, 17), (57, 19), (59, 22), (57, 25),
           (56, 26), (52, 26), (50, 29), (48, 30), (44, 30), (42, 31),
           (40, 32), (37, 31), (34.5, 32), (34, 34), (36, 36), (30, 36), (26, 38), (23, 36), (22, 37),
           (19, 40), (15, 40), (12, 42), (8, 44), (3, 43), (0, 40),
           (-2, 37), (-6, 36), (-9, 37)]
UK = [(-8, 58), (-5, 58), (-3, 56), (-1, 54), (0, 52), (1, 51), (-2, 50),
      (-5, 50), (-6, 52), (-8, 55)]
SUMATRA = [(95, 5), (98, 3), (100, 0), (103, -3), (105, -5), (106, -6),
           (104, -6), (102, -4), (100, -1), (97, 2)]
JAVA = [(105, -5.5), (108, -5.8), (111, -6.3), (114, -6.7), (114, -9.0),
        (110, -8.8), (107, -8.3), (105, -7.7)]
BORNEO = [(109, 1), (111, 3), (113, 4), (116, 6), (118, 2), (117, -1),
          (115, -3), (112, -3), (110, 0)]
NEW_GUINEA = [(131, -1), (136, -2), (141, -3), (146, -6), (147, -8),
              (142, -8), (138, -8), (134, -4), (131, -2)]
JAPAN = [(130, 31), (132, 33), (135, 34), (138, 35), (140, 38), (141, 41),
         (142, 44), (140, 42), (139, 38), (136, 36), (133, 34), (131, 32)]
AUSTRALIA = [(114, -22), (114, -30), (115, -35), (118, -35), (124, -33),
             (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
             (145, -38), (150, -37), (153, -32), (153, -27), (150, -22),
             (146, -19), (142, -15), (142, -11), (137, -12), (135, -15),
             (132, -12), (130, -13), (126, -14), (122, -17), (118, -20)]
CONTINENTS = [NORTH_AMERICA, SOUTH_AMERICA, AFRICA, EURASIA, UK, SUMATRA,
              JAVA, BORNEO, NEW_GUINEA, JAPAN, AUSTRALIA]

# ---------------------------------------------------------------- art
def chip(draw, box, label, font, bg=NAVY, fg=(255, 255, 255, 255)):
    """Solid chip with centred text, fully inside box; returns text bbox."""
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, radius=4, fill=bg)
    tw = draw.textlength(label, font=font)
    th = draw.textbbox((0, 0), label, font=font)
    tx = x0 + (x1 - x0 - tw) / 2
    ty = y0 + (y1 - y0 - (th[3] - th[1])) / 2 - th[1]
    bbox = draw.textbbox((tx, ty), label, font=font)
    assert bbox[0] >= x0 + 1 and bbox[1] >= y0 + 1 \
        and bbox[2] <= x1 - 1 and bbox[3] <= y1 - 1, \
        "chip text escapes chip: %s" % (bbox,)
    TEXT_BOXES.append((bbox, "chip:" + label))
    draw.text((tx, ty), label, font=font, fill=fg)
    return bbox


def balloon_art(draw, box):
    """Macy's balloon over a Manhattan street, on its own layer box."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(135, 180, 220, 255))
    # Clouds MUST be offset by the art box origin (x0, y0). The previous
    # version drew them at absolute coordinates (70, 34) etc., which put
    # three white ovals at y 18-46 -- inside the navy masthead band --
    # covering the E in THE, the D in WORLD and the N in ONE of the title.
    # Every cloud ellipse is now asserted inside this art box.
    for cx, cy, r in [(70, 34, 16), (300, 26, 20), (210, 18, 13)]:
        assert x0 + cx - r >= x0 and y0 + cy - r >= y0 \
            and x0 + cx + r <= x1 and y0 + cy + r <= y1, \
            "balloon cloud escapes art box: (%d, %d, r=%d)" % (cx, cy, r)
        draw.ellipse([x0 + cx - r, y0 + cy - r, x0 + cx + r, y0 + cy + r],
                     fill=(235, 242, 248, 255))
    # street + buildings at the bottom
    draw.rectangle([x0, y1 - 34, x1, y1], fill=(90, 96, 104, 255))
    for bx, bw, bh in [(16, 52, 74), (84, 44, 96), (144, 60, 66),
                       (220, 48, 88), (288, 56, 70), (352, 34, 60)]:
        draw.rectangle([bx, y1 - 34 - bh, bx + bw, y1 - 34], fill=(52, 60, 74, 255))
        for wy in range(y1 - 34 - bh + 8, y1 - 40, 14):
            for wx in range(bx + 7, bx + bw - 7, 14):
                draw.rectangle([wx, wy, wx + 6, wy + 7], fill=(250, 210, 90, 255))
    # the balloon: big red envelope with blue belly band + ropes
    draw.ellipse([x0 + 108, y0 + 8, x1 - 108, y0 + 118], fill=(196, 38, 38, 255))
    draw.ellipse([x0 + 108, y0 + 62, x1 - 108, y0 + 118], fill=(38, 76, 160, 255))
    draw.polygon([(x0 + 150, y0 + 116), (x0 + 238, y0 + 116),
                  (x0 + 214, y1 - 34), (x0 + 174, y1 - 34)],
                 fill=(120, 40, 40, 255))
    draw.line([x0 + 150, y0 + 116, x0 + 174, y1 - 34], fill=(60, 20, 20, 255), width=2)
    draw.line([x0 + 238, y0 + 116, x0 + 214, y1 - 34], fill=(60, 20, 20, 255), width=2)
    ART_BOXES.append((box, "art:balloon"))


def tanker_art(draw, box):
    """Burning tanker in the Strait, on its own layer box."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(24, 48, 84, 255))
    draw.rectangle([x0, y1 - 22, x1, y1], fill=(16, 34, 62, 255))
    for wy in range(y1 - 20, y1 - 2, 6):
        draw.line([x0 + 8, wy, x1 - 8, wy], fill=(52, 92, 138, 255), width=1)
    # hull + superstructure
    draw.polygon([(x0 + 40, y1 - 30), (x1 - 30, y1 - 30), (x1 - 62, y1 - 16),
                  (x0 + 52, y1 - 16)], fill=(18, 18, 18, 255))
    draw.rectangle([x1 - 150, y1 - 52, x1 - 96, y1 - 30], fill=(220, 220, 220, 255))
    draw.rectangle([x1 - 142, y1 - 62, x1 - 104, y1 - 52], fill=(180, 180, 180, 255))
    # flames
    for fx, fh in [(x0 + 90, 34), (x0 + 130, 44), (x0 + 176, 30), (x0 + 226, 40)]:
        draw.polygon([(fx - 16, y1 - 30), (fx, y1 - 30 - fh),
                      (fx + 16, y1 - 30)], fill=(255, 140, 0, 255))
        draw.polygon([(fx - 8, y1 - 30), (fx, y1 - 30 - fh + 14),
                      (fx + 8, y1 - 30)], fill=(255, 210, 60, 255))
    # a mine in the water, left
    mx, my = x0 + 34, y1 - 12
    draw.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=(10, 10, 10, 255))
    for dx, dy in [(-9, 0), (9, 0), (0, -9), (0, 9), (-6, -6), (6, -6),
                   (-6, 6), (6, 6)]:
        draw.line([mx, my, mx + dx, my + dy], fill=(10, 10, 10, 255), width=2)
    ART_BOXES.append((box, "art:tanker"))


def chart_art(draw, box):
    """Rebound chart: rising green bars + trend arrow, own layer box."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(238, 244, 238, 255))
    draw.line([x0 + 10, y1 - 12, x1 - 10, y1 - 12], fill=SLATE, width=1)
    bars = [14, 20, 16, 26, 34, 30, 44, 52]
    bw = (x1 - x0 - 60) // len(bars)
    for i, bh in enumerate(bars):
        bx = x0 + 24 + i * bw
        draw.rectangle([bx, y1 - 12 - bh, bx + bw - 6, y1 - 12],
                       fill=GREEN if i >= 4 else (110, 160, 120, 255))
    pts = [(x0 + 24 + i * bw + (bw - 6) // 2, y1 - 12 - bh - 6)
           for i, bh in enumerate(bars)]
    draw.line(pts, fill=NAVY, width=3)
    draw.polygon([(pts[-1][0], pts[-1][1]), (pts[-1][0] - 12, pts[-1][1] + 2),
                  (pts[-1][0] - 4, pts[-1][1] + 10)], fill=NAVY)
    ART_BOXES.append((box, "art:chart"))


CARD_ART_COLORS = {
    "gaza": ((70, 70, 78, 255), (196, 38, 38, 255)),
    "kyiv": ((40, 60, 100, 255), (255, 170, 0, 255)),
    "bogor": ((30, 90, 60, 255), (90, 160, 220, 255)),
    "court": ((90, 70, 40, 255), (220, 200, 120, 255)),
    "korea": ((120, 30, 30, 255), (240, 220, 60, 255)),
    "space": ((16, 24, 48, 255), (255, 255, 255, 255)),
    "uk": ((30, 60, 110, 255), (220, 220, 220, 255)),
    "moscow": ((70, 30, 60, 255), (255, 200, 60, 255)),
    "bangkok": ((60, 60, 60, 255), (255, 120, 0, 255)),
    "germany": ((30, 30, 30, 255), (255, 210, 0, 255)),
}


def card_art(draw, box, kind):
    """28 px mini-scene strip on top of a card: skyline + one accent."""
    bg, ac = CARD_ART_COLORS[kind]
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=bg)
    if kind == "space":
        for sx, sy in [(30, 8), (90, 14), (150, 6), (120, 20), (60, 20)]:
            draw.ellipse([x0 + sx - 1, y0 + sy - 1, x0 + sx + 1, y0 + sy + 1],
                         fill=(255, 255, 255, 255))
        draw.ellipse([x0 + 84, y0 + 4, x0 + 108, y0 + 24], fill=ac)
        draw.line([x0 + 84, y0 + 14, x0 + 60, y0 + 14], fill=ac, width=2)
    elif kind == "bogor":
        draw.polygon([(x0, y1), (x0 + 60, y0 + 6), (x0 + 120, y1)], fill=(20, 60, 40, 255))
        draw.polygon([(x0 + 90, y1), (x0 + 150, y0 + 10), (x1, y1)], fill=(20, 60, 40, 255))
        draw.rectangle([x0, y1 - 8, x1, y1], fill=ac)
    elif kind in ("kyiv", "gaza", "bangkok"):
        for bx, bw, bh in [(8, 26, 18), (42, 20, 24), (70, 30, 14),
                           (108, 24, 22), (140, 28, 16), (172, 20, 20)]:
            draw.rectangle([x0 + bx, y1 - bh, x0 + bx + bw, y1], fill=(20, 20, 24, 255))
        draw.polygon([(x0 + 96, y0 + 2), (x0 + 104, y0 + 12), (x0 + 88, y0 + 12)],
                     fill=ac)
    else:
        draw.rectangle([x0, y0 + 16, x1, y1], fill=(0, 0, 0, 60))
        draw.ellipse([x0 + 88, y0 + 4, x0 + 108, y0 + 24], fill=ac)
    ART_BOXES.append((box, "art:card:" + kind))

# ---------------------------------------------------------------- map
def make_map(map_box):
    """Draw the world map on its own layer, exactly map_box sized.

    Returns (layer, pin_dots) where pin_dots is a list of
    (label, true_xy, dot_xy) in layer coordinates.
    """
    mw, mh = map_box[2] - map_box[0], map_box[3] - map_box[1]
    layer = Image.new("RGBA", (mw, mh), SEA)
    d = ImageDraw.Draw(layer)
    lon0, lon1, lat0, lat1 = -170.0, 190.0, 85.0, -60.0

    def px(lon, lat):
        x = (lon - lon0) / (lon1 - lon0) * mw
        y = (lat0 - lat) / (lat0 - lat1) * mh
        return (x, y)

    # Graticule first, so it shows only on the sea; land covers it.
    for lon in range(-150, 181, 30):
        x, _ = px(lon, 0)
        d.line([(x, 0), (x, mh)], fill=(140, 175, 200, 255), width=1)
    for lat in range(-60, 86, 30):
        _, y = px(0, lat)
        d.line([(0, y), (mw, y)], fill=(140, 175, 200, 255), width=1)
    for poly in CONTINENTS:
        d.polygon([px(lon, lat) for lon, lat in poly],
                  fill=LAND, outline=LAND_EDGE)
    pin_dots = []
    for label, lon, lat, ndx, ndy in PINS:
        tx, ty = px(lon, lat)
        dx, dy = tx + ndx, ty + ndy
        pin_dots.append((label, (tx, ty), (dx, dy)))
    # PIN ON LAND, checked on pixels, not on geometry: the centre of
    # every pin dot must sit on a drawn land pixel of this layer.
    # All checks run before any leader line is drawn, so no line can
    # repaint a dot centre before it is tested.
    for label, _t, (dx, dy) in pin_dots:
        got = layer.getpixel((int(dx), int(dy)))[:3]
        assert got == LAND[:3], \
            "pin %s off land at (%.1f, %.1f): pixel %s" % (label, dx, dy, got)
    for label, (tx, ty), (dx, dy) in pin_dots:
        ndx, ndy = dx - tx, dy - ty
        if ndx or ndy:
            d.line([(tx, ty), (dx, dy)], fill=(60, 60, 60, 255), width=1)
            d.ellipse([tx - 2, ty - 2, tx + 2, ty + 2], fill=RED)
    return layer, pin_dots


# ---------------------------------------------------------------- render
def render():
    img = Image.new("RGBA", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    f_title = F(True, 30)
    f_sub = F(False, 11)
    f_kick = F(True, 10)
    f_h1 = F(True, 21)
    f_deck = F(False, 12)
    f_why = F(False, 11)
    f_stat = F(True, 12)
    f_h2 = F(True, 13)
    f_deck2 = F(False, 11)
    f_why2 = F(False, 10)
    f_stat2 = F(True, 10)
    f_ckick = F(True, 9)
    f_chead = F(True, 11)
    f_cdeck = F(False, 10)
    f_cstat = F(True, 9)
    f_also = F(False, 9)
    f_also_h = F(True, 11)
    f_idx = F(False, 9)
    f_dc_h = F(True, 11)
    f_dc = F(False, 11)
    f_tl_l = F(True, 10)
    f_tl = F(False, 10)
    f_ft = F(False, 10)
    f_pin = F(True, 7)

    # ---- masthead (y 0..56)
    d.rectangle([0, 0, W, 56], fill=NAVY)
    d.rectangle([0, 56, W, 59], fill=GOLD)
    mbox = (0, 0, W, 56)
    text(d, (MARGIN, 12), "THE WORLD IN ONE DAY", f_title, (255, 255, 255, 255),
         mbox, "masthead:title")
    right = "THURSDAY 26 NOVEMBER 2026  \u00b7  50 STORIES  \u00b7  10 REGIONS"
    rw = d.textlength(right, font=f_sub)
    text(d, (W - MARGIN - rw, 22), right, f_sub, (220, 225, 235, 255),
         mbox, "masthead:date")

    # ---- hero 1: full-width banner (y 60..230)
    h1_box = (MARGIN, 60, W - MARGIN, 230)
    d.rectangle(h1_box, fill=(255, 255, 255, 255), outline=LINE, width=1)
    art1 = (MARGIN + 1, 61, 400, 229)
    balloon_art(d, art1)
    # Defence in depth for the masthead title: redraw the title and the
    # date line AFTER all hero art has been drawn, so the title text is
    # always the topmost layer and no art shape can ever cover a letter.
    # (The cloud bug above is fixed at its root, but the title must not
    # depend on any single art function behaving.)
    d.text((MARGIN, 12), "THE WORLD IN ONE DAY", font=f_title,
           fill=(255, 255, 255, 255))
    d.text((W - MARGIN - rw, 22), right, font=f_sub, fill=(220, 225, 235, 255))
    chip(d, (art1[0] + 8, art1[1] + 8, art1[0] + 78, art1[1] + 30),
         "100TH", F(True, 13), bg=NAVY)
    tx0 = 412
    tw = W - MARGIN - tx0
    text(d, (tx0, 66), HERO1[0], f_kick, RED, h1_box, "h1:kicker")
    y = 84
    for line in wrap(d, HERO1[1], f_h1, tw):
        text(d, (tx0, y), line, f_h1, INK, h1_box, "h1:headline")
        y += 25
    assert y <= 134, "h1 headline overflow: %d" % y
    y = 120
    for line in HERO1[2]:
        fit_check(d, line, f_deck, tw, "h1:deck")
        text(d, (tx0, y), line, f_deck, (40, 40, 40, 255), h1_box, "h1:deck")
        y += 15
    y = 156
    text(d, (tx0, y), "WHY IT MATTERS", F(True, 9), GOLD, h1_box, "h1:why-label")
    y += 12
    for line in HERO1[3]:
        fit_check(d, line, f_why, tw, "h1:why")
        text(d, (tx0, y), line, f_why, (40, 40, 40, 255), h1_box, "h1:why")
        y += 13
    stat_box = (tx0, 200, W - MARGIN - 2, 226)
    d.rectangle(stat_box, fill=NAVY)
    fit_check(d, HERO1[4], f_stat, tw - 16, "h1:stat")
    text(d, (tx0 + 8, 205), HERO1[4], f_stat, (255, 255, 255, 255),
         (tx0, 200, W - MARGIN, 228), "h1:stat")

    # ---- heroes 2 + 3: twin columns (y 234..420)
    twins = [(HERO2, (MARGIN, 234, 508, 420), tanker_art, "2M", F(True, 12)),
             (HERO3, (516, 234, W - MARGIN, 420), chart_art, "+1.6%", F(True, 12))]
    for hero, box, artfn, chip_label, chip_font in twins:
        d.rectangle(box, fill=(255, 255, 255, 255), outline=LINE, width=1)
        art = (box[0] + 1, box[1] + 1, box[2] - 1, box[1] + 71)
        artfn(d, art)
        chip(d, (art[0] + 8, art[1] + 8, art[0] + 62, art[1] + 28),
             chip_label, chip_font, bg=NAVY)
        tx = box[0] + 10
        tw2 = box[2] - 10 - tx
        text(d, (tx, box[1] + 76), hero[0], f_kick, RED, box, "twin:kicker")
        y = box[1] + 90
        for line in wrap(d, hero[1], f_h2, tw2):
            text(d, (tx, y), line, f_h2, INK, box, "twin:headline")
            y += 16
        assert y <= box[1] + 122, "twin headline overflow: %d" % y
        y = box[1] + 122
        for line in hero[2]:
            fit_check(d, line, f_deck2, tw2, "twin:deck")
            text(d, (tx, y), line, f_deck2, (40, 40, 40, 255), box, "twin:deck")
            y += 13
        y = box[1] + 138
        text(d, (tx, y), "WHY IT MATTERS", F(True, 9), GOLD, box, "twin:why-label")
        y += 11
        for line in hero[3]:
            fit_check(d, line, f_why2, tw2, "twin:why")
            text(d, (tx, y), line, f_why2, (40, 40, 40, 255), box, "twin:why")
            y += 11
        y = box[1] + 172
        fit_check(d, hero[4], f_stat2, tw2, "twin:stat")
        text(d, (tx, y), hero[4], f_stat2, NAVY, box, "twin:stat")
    # ---- cards 2 x 5 (y 424..612)
    for i, (kicker, headline, deck, stat, kind) in enumerate(CARDS):
        col, row = i % 5, i // 5
        cx = MARGIN + col * 200
        cy = 424 + row * 96
        box = (cx, cy, cx + 196, cy + 92)
        d.rectangle(box, fill=(255, 255, 255, 255), outline=LINE, width=1)
        d.rectangle([cx, cy, cx + 196, cy + 3], fill=RED)
        art = (cx + 1, cy + 4, cx + 195, cy + 30)
        card_art(d, art, kind)
        text(d, (cx + 6, cy + 33), kicker, f_ckick, RED, box, "card:kicker")
        lines = wrap(d, headline, f_chead, 184)
        assert len(lines) <= 2, "card %d headline wraps to %d lines" % (i + 1, len(lines))
        y = cy + 45
        for line in lines:
            text(d, (cx + 6, y), line, f_chead, INK, box, "card:headline")
            y += 13
        fit_check(d, deck, f_cdeck, 184, "card:deck")
        text(d, (cx + 6, cy + 71), deck, f_cdeck, (40, 40, 40, 255), box, "card:deck")
        fit_check(d, stat, f_cstat, 184, "card:stat")
        text(d, (cx + 6, cy + 80), stat, f_cstat, NAVY, box, "card:stat")

    # ---- map (left) + ALSO (right), y 616..852
    map_panel = (MARGIN, 616, 428, 852)
    d.rectangle(map_panel, fill=(255, 255, 255, 255), outline=LINE, width=1)
    text(d, (MARGIN + 8, 620), "WORLD MAP \u2014 12 PLACES IN TODAY'S NEWS",
         f_also_h, NAVY, map_panel, "map:header")
    map_box = (20, 638, 420, 796)
    layer, pin_dots = make_map(map_box)
    img.paste(layer, (map_box[0], map_box[1]))
    ART_BOXES.append((map_box, "art:map"))
    # numbered pin dots, drawn on the main image after the paste
    for n, (label, _true_xy, dot_xy) in enumerate(pin_dots, start=1):
        ax = map_box[0] + dot_xy[0]
        ay = map_box[1] + dot_xy[1]
        d.ellipse([ax - 6, ay - 6, ax + 6, ay + 6], fill=RED,
                  outline=(255, 255, 255, 255), width=1)
        num = str(n)
        nw = d.textlength(num, font=f_pin)
        nh = d.textbbox((0, 0), num, font=f_pin)
        nx = ax - nw / 2
        ny = ay - (nh[3] - nh[1]) / 2 - nh[1]
        bbox = d.textbbox((nx, ny), num, font=f_pin)
        assert bbox[2] - bbox[0] <= 14, "pin %d number too wide" % n
        TEXT_BOXES.append((bbox, "pin:%d" % n))
        d.text((nx, ny), num, font=f_pin, fill=(255, 255, 255, 255))
        circ = (ax - 6, ay - 6, ax + 6, ay + 6)
        assert circ[0] >= map_box[0] + 2 and circ[1] >= map_box[1] + 2 \
            and circ[2] <= map_box[2] - 2 and circ[3] <= map_box[3] - 2, \
            "pin %d circle escapes map panel" % n
    # PIN INDEX: 3 columns x 4 rows under the map
    idx_y = 802
    for n, (label, _t, _d) in enumerate(pin_dots, start=1):
        col, row = (n - 1) % 3, (n - 1) // 3
        ix = MARGIN + 8 + col * 138
        iy = idx_y + row * 12
        s = "%d %s" % (n, label)
        fit_check(d, s, f_idx, 132, "pin-index")
        text(d, (ix, iy), s, f_idx, INK, map_panel, "pin-index")

    also_panel = (436, 616, W - MARGIN, 852)
    d.rectangle(also_panel, fill=(255, 255, 255, 255), outline=LINE, width=1)
    text(d, (436 + 8, 620), "ALSO IN THE NEWS \u2014 37 MORE STORIES",
         f_also_h, NAVY, also_panel, "also:header")
    col_w = 282
    rows_per_col = 19
    for i, item in enumerate(ALSO):
        col = 0 if i < rows_per_col else 1
        row = i if i < rows_per_col else i - rows_per_col
        ax = 436 + 8 + col * (col_w + 8)
        ay = 636 + row * 11.2
        fit_check(d, "\u2022  " + item, f_also, col_w, "also:item")
        text(d, (ax, ay), "\u2022  " + item, f_also, (30, 30, 30, 255),
             also_panel, "also:item")

    # ---- DATE CHECK strip (y 854..898), gold
    dc_box = (MARGIN, 854, W - MARGIN, 898)
    d.rectangle(dc_box, fill=GOLD_BG, outline=GOLD, width=1)
    text(d, (MARGIN + 8, 857), DATECHECK_HEAD, f_dc_h, (90, 60, 0, 255),
         dc_box, "datecheck:head")
    y = 857 + 13
    for line in DATECHECK:
        fit_check(d, line, f_dc, CW - 16, "datecheck:line")
        text(d, (MARGIN + 8, y), line, f_dc, (40, 30, 0, 255), dc_box, "datecheck:line")
        y += 12

    # ---- timeline strip (y 900..938)
    tl_box = (MARGIN, 900, W - MARGIN, 938)
    d.rectangle(tl_box, fill=(255, 255, 255, 255), outline=LINE, width=1)
    d.line([(MARGIN + 8, 919), (W - MARGIN - 8, 919)], fill=SLATE, width=1)
    seg = CW / len(TIMELINE)
    for i, (label, rest) in enumerate(TIMELINE):
        cx = MARGIN + seg * i + seg / 2
        d.ellipse([cx - 3, 916, cx + 3, 922], fill=RED)
        s = label + " " + rest
        fit_check(d, s, f_tl, seg - 8, "timeline:item")
        tw_ = d.textlength(s, font=f_tl)
        text(d, (cx - tw_ / 2, 924), s, f_tl, INK, tl_box, "timeline:item")

    # ---- footer (y 942..1020)
    ft_box = (0, 942, W, 1020)
    d.line([(MARGIN, 946), (W - MARGIN, 946)], fill=LINE, width=1)
    text(d, (MARGIN, 952),
         "Sources: Reuters  \u00b7  AP  \u00b7  BBC  \u00b7  CNN  \u00b7  Xinhua  \u00b7  NPR  \u00b7  UKMTO  \u00b7  ONS  \u00b7  FCC",
         f_ft, SLATE, ft_box, "footer:sources")
    text(d, (MARGIN, 968),
         "[C] confirmed  \u00b7  [R] reported  \u00b7  [CL] claim  \u00b7  All events 26 Nov 2026 unless noted",
         f_ft, SLATE, ft_box, "footer:legend")
    text(d, (MARGIN, 984),
         "Regions: North America  \u00b7  Latin America  \u00b7  Middle East  \u00b7  Europe  \u00b7  UK  \u00b7  Russia\u2013Ukraine  \u00b7  East Asia  \u00b7  Southeast Asia  \u00b7  Africa  \u00b7  Oceania",
         f_ft, SLATE, ft_box, "footer:regions")
    text(d, (MARGIN, 1000),
         "THE WORLD IN ONE DAY  \u00b7  news-image-20261126  \u00b7  b157  \u00b7  Layout V153",
         f_ft, SLATE, ft_box, "footer:credit")

    # ---------------------------------------------------------------- asserts
    # A0. The masthead title ink must not intersect ANY art box. The
    # title is NOT excluded from the art-vs-text check (no "chip
    # art-internal" exception may ever cover title text): the title bbox
    # recorded at draw time is checked against every art region.
    title_boxes = [tb for tb, tl in TEXT_BOXES if tl == "masthead:title"]
    assert len(title_boxes) == 1, "masthead title bbox missing"
    for ab, alabel in ART_BOXES:
        assert not overlaps(title_boxes[0], ab), \
            "masthead title overlaps art %s: %s vs %s" % (alabel, title_boxes[0], ab)
    # A0b. The masthead band itself (y 0..56) must contain no art shape:
    # every art box must start at or below the gold rule (y 59).
    for ab, alabel in ART_BOXES:
        assert ab[1] >= 59, \
            "art %s reaches into the masthead band: %s" % (alabel, ab)
    # A. Text fully inside its parent box (checked at draw time) and no
    #    text box overlaps any art box. Art-internal labels (chips on the
    #    hero scenes, pin numbers on the map) sit inside art by design
    #    and are checked against their own chip / circle instead.
    for tb, tlabel in TEXT_BOXES:
        if tlabel.startswith(("chip:", "pin:")):
            continue
        for ab, alabel in ART_BOXES:
            assert not overlaps(tb, ab), \
                "text %s overlaps art %s: %s vs %s" % (tlabel, alabel, tb, ab)
    # B. Map panel does not intersect any card / ALSO text box.
    for tb, tlabel in TEXT_BOXES:
        if tlabel.startswith(("pin:", "pin-index", "map:")):
            continue
        assert not overlaps(tb, map_box), \
            "text %s overlaps map panel: %s" % (tlabel, tb)
    # C. Pin dots pairwise separated (>= 13 px) and inside the map panel.
    dots = [(map_box[0] + dot[0], map_box[1] + dot[1])
            for _l, _t, dot in pin_dots]
    for i in range(len(dots)):
        for j in range(i + 1, len(dots)):
            dx = dots[i][0] - dots[j][0]
            dy = dots[i][1] - dots[j][1]
            assert dx * dx + dy * dy >= 13 * 13, \
                "pins %d and %d too close" % (i + 1, j + 1)
    # D. Timeline labels unique; every item <= 28 chars.
    labels = [lab for lab, _ in TIMELINE]
    assert len(set(labels)) == len(labels), "timeline labels not unique"
    for lab, rest in TIMELINE:
        assert len(lab + " " + rest) <= 28, "timeline item too long: %r" % (lab + " " + rest)
    # E. Banned-story phrases must NOT appear in heroes / cards / ALSO.
    banned = ["Shenzhou", "Cartagena", "Australia", "energy cap", "Huawei",
              "COP31", "Cairo tanker", "AWACS", "NATO sends AWACS"]
    hero_card_text = [HERO1[1], HERO2[1], HERO3[1]]
    hero_card_text += [x for h in (HERO1, HERO2, HERO3) for x in h[2] + h[3] + [h[4]]]
    hero_card_text += [x for c in CARDS for x in c[:4]]
    for phrase in banned:
        for s in hero_card_text + ALSO:
            assert phrase not in s, "banned phrase %r in content: %r" % (phrase, s)
    # F. DATE CHECK holds exactly the seven banned stories, and nothing else.
    dc_all = " ".join(DATECHECK)
    for phrase in ["COP31", "Shenzhou-24", "Cairo tanker", "Cartagena",
                   "Australia", "energy cap", "Huawei"]:
        assert phrase in dc_all, "DATE CHECK missing %r" % phrase
    assert "tariffs announced" not in dc_all, "DATE CHECK must not say tariffs announced"
    assert "Ras Tanura" not in dc_all, "DATE CHECK must not contain Ras Tanura"
    # G. Counts and single-mention rules across all drawn text.
    all_text = " | ".join(hero_card_text + ALSO + DATECHECK)
    assert all_text.count("Ras Tanura") == 1, "Ras Tanura count %d" % all_text.count("Ras Tanura")
    assert all_text.count("Philadelphia") == 1, "Philadelphia count %d" % all_text.count("Philadelphia")
    assert "Bangchak" not in all_text, "Bangchak must not appear"
    assert "third senior Hamas official" not in all_text.lower()
    assert "Kryvyi Rih" in all_text, "Kryvyi Rih spelling missing"
    assert "grandmaster of politics" in all_text, "Kushner quote missing"
    assert "Bank of Korea raises rate 0.25pp to 3.25%" in all_text
    assert "Brazil wins WTO" not in all_text
    assert "Gold $3,572/oz, down 0.2% on Thursday [C]" in all_text, \
        "gold ALSO replacement item missing"
    assert "AWACS" not in all_text, "AWACS must not appear anywhere"
    assert len(ALSO) == 37 and len(CARDS) == 10
    assert 3 + 10 + 37 == 50, "story count is not 50"
    # H. Every card and every ALSO item carries a literal [C]/[R]/[CL];
    #    every ALSO item about 25 Nov carries [CL] + the text "25 Nov".
    for c in CARDS:
        assert any(t in c[0] for t in ("[C]", "[R]", "[CL]")), "card tag missing: %r" % (c[0],)
    for item in ALSO:
        assert any(t in item for t in ("[C]", "[R]", "[CL]")), "ALSO tag missing: %r" % item
        if "25 Nov" in item:
            assert "[CL]" in item, "25 Nov ALSO item not [CL]: %r" % item
    # I. Hero deck and WHY are different, complete sentences.
    for h in (HERO1, HERO2, HERO3):
        assert " ".join(h[2]) != " ".join(h[3]), "hero deck == WHY"
        assert h[2][-1].rstrip().endswith((".", "!", "?")), "hero deck not a sentence"
        assert h[3][-1].rstrip().endswith((".", "!", "?")), "hero WHY not a sentence"
    # J. ALSO items are distinct stories (no exact duplicates).
    norm = [" ".join(s.lower().split()) for s in ALSO]
    assert len(set(norm)) == len(norm), "duplicate ALSO item"
    img.save("entry.png")
    data = open("entry.png", "rb").read()
    assert len(data) <= 1024 * 1024, "entry.png over 1 MiB: %d" % len(data)
    sha = hashlib.sha256(data).hexdigest()
    print("entry.png %dx%d %d bytes sha256=%s" % (W, H, len(data), sha))
    print("stories=50 (3 heroes + 10 cards + 37 ALSO) regions=10 layout=V153")
    print("asserts: A0+A-J passed (masthead title clear of all art; AWACS banned)")


def main():
    render()


if __name__ == "__main__":
    main()
