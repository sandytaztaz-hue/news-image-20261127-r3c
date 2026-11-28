#!/usr/bin/env python3
"""R3c broadsheet generator — written from scratch for the R3c fix.

Builds a 1024x1024 news broadsheet: "The World in One Day — Friday 27
November 2026".  All story text lives in this file (from the brief).
No network, no vendored libraries; Pillow + system fonts only.

Layout budget (y, px) — the R3b defect was the ALSO list: 9 rows per
column colliding with the DATE CHECK box, and item 39 running off the
right edge.  This build gives ALSO a full 9 x 16 px rows, an 8 px gap,
and auto-fits the ALSO type so the longest line (item 39) fits inside
the right margin:
  top bar 0-26 | masthead 28-80 | kicker 82-106 | fields 108-122
  timeline 124-156 | map cards 158-240 | heroes 242-448
  small cards 450-620 | WHERE header 622-638 | map 640-712
  legend 714-728 | ALSO header 726-746 | ALSO rows 748-892
  DATE CHECK 900-990 | footer 996-1010
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
M = 10                      # side margin
CW = W - 2 * M              # content width = 1004

PAPER = (246, 241, 231)
INK = (24, 24, 24)
NAVY = (14, 38, 92)
NAVY_D = (10, 28, 68)
RED = (198, 16, 46)
RED_D = (160, 10, 36)
GOLD = (212, 175, 55)
TAN = (216, 198, 144)
SEA = (207, 227, 238)
GREY = (90, 90, 90)
HAIR = (150, 140, 120)

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS_I = "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf"
COND = "/usr/share/fonts/truetype/noto/NotoSans-Condensed.ttf"
COND_B = "/usr/share/fonts/truetype/noto/NotoSans-CondensedBold.ttf"

_cache = {}


def F(path, size):
    key = (path, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, size)
    return _cache[key]


def wrap(text, font, width):
    """Greedy word wrap; returns list of lines, each <= width px."""
    words = text.split(" ")
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if font.getlength(trial) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(d, x, y, text, font, width, fill, leading=None, max_lines=None):
    """Draw wrapped text; returns y just below the last line."""
    leading = leading or int(font.size * 1.22)
    lines = wrap(text, font, width)
    if max_lines is not None:
        lines = lines[:max_lines]
    for ln in lines:
        d.text((x, y), ln, font=font, fill=fill)
        y += leading
    return y


def text_w(font, s):
    return font.getlength(s)


# ---------------------------------------------------------------- data
TOP_LEFT = "THE WORLD IN ONE DAY"
TOP_RIGHT = "40 STORIES, 9 REGIONS, 14 FIELDS, EVERY ONE FIRST REPORTED FRI 27 NOV 2026"
MASTHEAD = "Friday 27 November 2026"
KICKER = "Drones kill two Italians in Kuwait  ·  Storm leaves 961,000 in the dark  ·  EU summit wraps up"
FIELDS = ("Politics 4  ·  Sport 7  ·  Law 6  ·  Economy 3  ·  War 5  ·  Business 1  ·  "
          "Disaster 2  ·  Education 2  ·  Space 1  ·  Defence 3  ·  Tech 3  ·  "
          "Society 1  ·  Migration 1  ·  Nuclear 1")

TIMELINE = [
    ("01:00", "Storm peak 961,000"),
    ("06:00", "Kyiv missiles strike"),
    ("09:00", "EU summit wraps"),
    ("12:00", "Tata Trusts to court"),
    ("14:00", "NZ final result"),
    ("17:00", "Ramaphosa wins"),
    ("20:00", "Kim vows nukes"),
    ("21:00", "Parade postponed"),
]

MAP_CARDS = [
    ("KUWAIT", "CONFIRMED", "2 KILLED", "kuwait"),
    ("NEW YORK", "REPORTED", "961,000 DARK", "newyork"),
    ("BRUSSELS", "OFFICIAL", "2028–34 BUDGET", "brussels"),
]
NUMBERS = [
    ("961,000", "customers dark at the peak"),
    ("2", "Italians killed in Kuwait"),
    ("10", "killed in Gaza strikes"),
    ("8", "dead in the Karachi collapse"),
    ("77,000", "UK net migration, lowest since 1997"),
    ("65/130", "NZ coalition seats, one short"),
]

HEROES = [
    dict(num=1, place="KUWAIT", field="WAR", art="kuwait",
         head="Iranian drones kill two Italians in Kuwait",
         body=("Two Italian nationals died when Iranian drones struck Kuwait. "
               "Officials in Rome confirmed on Friday. The attack drew a sharp "
               "demand for answers from Italy."),
         why="Two Italians dead — Rome demands answers from Tehran.",
         source="NYT", status="CONFIRMED"),
    dict(num=2, place="NEW YORK", field="STORM", art="storm",
         head="Storm leaves 961,000 in the dark",
         body=("PowerOutage.us counted 961,000 customers without power at the "
               "peak of the Thanksgiving storm; more than 600,000 were still "
               "out on Friday morning. The Macy's parade moves to Saturday — "
               "a first."),
         why="600,000-plus still dark; the parade postponed for the first time ever.",
         source="AP", status="REPORTED"),
    dict(num=3, place="BRUSSELS", field="POLITICS", art="brussels",
         head="EU summit ends with budget deal undone",
         body=("Leaders closed two days of talks on the 2028–34 budget and "
               "Ukraine funding without a final deal. Twenty-four states backed "
               "a €45bn loan for Kyiv in 2027; a decision waits until December."),
         why="Seven years of spending hinge on a single deal.",
         source="EU Council", status="OFFICIAL"),
]

SMALL = [
    dict(num=4, place="GAZA", field="WAR", band="10 KILLED",
         head="Israel kills 10 in Gaza",
         body="Strikes continued across Gaza on Friday as Hamas weighed its response.",
         source="Reuters", status="REPORTED"),
    dict(num=5, place="KYIV", field="WAR", band="MISSILES HIT",
         head="Russian missiles hit Kyiv",
         body="Missiles struck the capital; the mayor reported damage as residents took shelter.",
         source="AP", status="REPORTED"),
    dict(num=6, place="RIYADH", field="WAR", band="2 DOWN",
         head="Saudis down two Houthi missiles",
         body="Air defences intercepted two missiles; no damage was reported in Riyadh.",
         source="Reuters", status="CONFIRMED"),
    dict(num=7, place="LONDON", field="MIGRATION", band="SINCE 1997",
         head="UK migration falls to record low",
         body="Net migration hit its lowest since 1997 as arrivals fell and new rules bit.",
         source="ONS", status="OFFICIAL"),
    dict(num=8, place="PYONGYANG", field="NUCLEAR", band="MORE NUKES",
         head="Kim vows more nuclear weapons",
         body="Kim pledged a bigger arsenal and brushed off a fresh overture from Trump.",
         source="KCNA", status="CLAIM"),
    dict(num=9, place="PRETORIA", field="POLITICS", band="COURT WIN",
         head="Ramaphosa wins court fight",
         body="The president won his bid to overturn the impeachment report against him.",
         source="Reuters", status="CONFIRMED"),
    dict(num=10, place="STRAIT OF HORMUZ", field="MIDDLE EAST", band="2 TANKERS",
         head="Tankers hit near Hormuz as oil jumps",
         body="Iran said two tankers were hit by mines off Khasab; Brent rose to about $87.71.",
         source="Reuters", status="CLAIM"),
    dict(num=11, place="WELLINGTON", field="ELECTION", band="65–65 DEADLOCK",
         head="NZ coalition falls one short",
         body="65 of 130, one short; 65–65 deadlock. Opportunity Party, with 7 seats, decides.",
         source="Electoral Commission", status="OFFICIAL"),
    dict(num=12, place="KARACHI", field="DISASTER", band="8 DEAD",
         head="Karachi collapse: 8 dead, 10 missing",
         body="The toll rose to eight dead by Friday, with ten missing and fourteen injured.",
         source="AP", status="REPORTED"),
    dict(num=13, place="NEW DELHI", field="COURT", band="COURT RULES",
         head="Top court: PMLA needs a judge",
         body="A PMLA attachment needs a judicial member, the court ruled, tightening rules.",
         source="Supreme Court", status="OFFICIAL"),
]

REGIONS = [
    ("Europe", (43, 94, 167)), ("Middle East", (200, 16, 46)),
    ("South Asia", (232, 134, 42)), ("East Asia", (14, 138, 123)),
    ("South-East Asia", (61, 155, 79)), ("North America", (123, 79, 192)),
    ("Oceania", (47, 163, 216)), ("Africa", (138, 109, 59)),
    ("Global", (138, 138, 138)),
]
REGION = {name: col for name, col in REGIONS}

# (number, city, region, headline, source)
ALSO = [
    (14, "NEW DELHI", "South Asia", "Top court quashes ex-MP's release", "Supreme Court"),
    (15, "NEW DELHI", "South Asia", "Cabinet clears ₹11,000-crore plan", "Government"),
    (16, "NEW DELHI", "South Asia", "IIT adds 6,000 AI and robotics seats", "IIT"),
    (17, "NEW DELHI", "South Asia", "SpaceX shares jump over 4.5%", "Market report"),
    (18, "BEIJING", "East Asia", "Border areas described as generally stable", "China"),
    (19, "BEIJING", "East Asia", "Drones reshape Asia's militaries", "Reuters"),
    (20, "WASHINGTON", "North America", "Army hails an Iowa blast win", "US Army"),
    (21, "WASHINGTON", "North America", "Huang cleared of threat", "Reuters"),
    (22, "DOHA", "Middle East", "India v Sri Lanka A semi-final", "Asia Cup"),
    (23, "CHRISTCHURCH", "Oceania", "India begin 2nd Test at 11 a.m.", "NZC"),
    (24, "SYDNEY", "Oceania", "Sinner out of Australian Open, knee injury", "ATP"),
    (25, "LONDON", "Europe", "Barrett to captain All Blacks v England", "NZR"),
    (26, "PARIS", "Europe", "Depardieu faces trial over 2018 rape case", "AFP"),
    (27, "ISLAMABAD", "South Asia", "PM orders fast cybercrime reforms", "Government"),
    (28, "ISLAMABAD", "South Asia", "Assembly backs JAAC talks", "AJK"),
    (29, "GENEVA", "Europe", "Gukesh faces Sindarov in Game 4", "FIDE"),
    (30, "SAN FRANCISCO", "North America", "Claude artifacts become apps", "Anthropic"),
    (31, "PARIS", "Europe", "Chess game ends in a draw", "FIDE"),
    (32, "MUMBAI", "South Asia", "Flipkart CEO to step down", "Company"),
    (33, "AUCKLAND", "Oceania", "Friday deals no cheaper", "Consumer NZ"),
    (34, "WELLINGTON", "Oceania", "English curriculum paused", "Ministry"),
    (35, "SYDNEY", "Oceania", "Khan out of the BBL", "DP World Tour"),
    (36, "NEW YORK", "North America", "Markets reopen for a short session", "NYSE"),
    (37, "SINGAPORE", "South-East Asia", "Nvidia chip halt hits local firms", "SCMP"),
    (38, "MUMBAI", "South Asia", "Tata Trusts fight chief pick in court", "Mint"),
    (39, "WASHINGTON", "North America", "Hackers breach cloud used by US Air Force", "Reuters"),
    (40, "UNITED NATIONS", "Global", "UN names 16 hunger hotspots", "UN"),
]

DATE_INTRO = ("Every story on this page happened or was first reported on "
              "Friday 27 November 2026 (UTC).")
DATE_LEFT = ("LEFT OUT — they happened on an earlier day: Bangkok refinery blast, "
             "26 Nov · Cairo tanker fire, 31 dead, 25 Nov · Israel kills Hamas "
             "deputy minister in Gaza, 26 Nov · Congo Ebola passes 12,000 cases, "
             "26 Nov · Chess Game 3 ends in a draw, 26 Nov · FedEx jet overruns "
             "Miami runway, 26 Nov · Hong Kong mourns Wang Fuk Court fire dead, "
             "one year on, 26 Nov.")
DATE_SURE = ("HOW SURE — CONFIRMED means two or more outlets; OFFICIAL means on "
             "the record; REPORTED means one outlet; CLAIM means one side's account.")
DATE_SRC = ("Sources: Reuters, AP, NYT, ONS, Electoral Commission, KCNA, Mint, "
            "FIDE, AFP, NZC, Anthropic, NYSE, Consumer NZ, EU Council, Supreme "
            "Court, US Army, White House, NZTA, Asia Cup, IIT, Ministry, China, "
            "PowerOutage.us, SCMP, UN, ATP, NZR.")
FOOTER = ("Every story above happened or was first reported on Friday 27 November "
          "2026. All drawings original, made for this page.")

STATUS_FILL = {"CONFIRMED": (27, 122, 61), "OFFICIAL": NAVY,
               "REPORTED": (192, 122, 0), "CLAIM": (138, 47, 47)}

# ---------------------------------------------------------------- helpers

def status_pill(d, x_right, y, status, size=9):
    """Right-aligned status pill; returns its left x."""
    f = F(SANS_B, size)
    tw = text_w(f, status)
    w = int(tw + 10)
    h = size + 7
    d.rounded_rectangle([x_right - w, y, x_right, y + h], radius=3,
                        fill=STATUS_FILL[status])
    d.text((x_right - w + 5, y + 3), status, font=f, fill=(255, 255, 255))
    return x_right - w


def num_disc(d, cx, cy, n, r=9):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED,
              outline=(255, 255, 255), width=1)
    f = F(SANS_B, 11)
    s = str(n)
    d.text((cx - text_w(f, s) / 2, cy - 6), s, font=f, fill=(255, 255, 255))


def pin(d, x, y, n):
    d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=RED,
              outline=(255, 255, 255), width=2)
    f = F(SANS_B, 9)
    s = str(n)
    d.text((x - text_w(f, s) / 2, y - 5), s, font=f, fill=(255, 255, 255))


# ------------------------------------------------------- small artworks

def mini_map(d, x0, y0, w, h, kind):
    """Stylised locator map: pale ground, tan land blob, red dot."""
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(238, 240, 230),
                outline=(120, 110, 90))
    cx, cy = x0 + w / 2, y0 + h / 2
    if kind == "kuwait":
        pts = [(cx - 70, cy + 12), (cx - 40, cy - 14), (cx + 10, cy - 18),
               (cx + 70, cy - 6), (cx + 60, cy + 16), (cx - 10, cy + 18)]
        dot = (cx + 18, cy + 2)
    elif kind == "newyork":
        pts = [(cx - 80, cy - 16), (cx - 30, cy - 18), (cx + 20, cy - 10),
               (cx + 75, cy - 14), (cx + 70, cy + 14), (cx - 20, cy + 18),
               (cx - 70, cy + 10)]
        dot = (cx + 48, cy - 2)
    else:  # brussels
        pts = [(cx - 75, cy + 14), (cx - 60, cy - 14), (cx - 10, cy - 18),
               (cx + 55, cy - 12), (cx + 75, cy + 8), (cx + 10, cy + 18)]
        dot = (cx - 8, cy + 0)
    d.polygon(pts, fill=TAN, outline=(150, 130, 90))
    d.ellipse([dot[0] - 5, dot[1] - 5, dot[0] + 5, dot[1] + 5], fill=RED,
              outline=(255, 255, 255), width=1)


def hero_art(d, x0, y0, w, h, kind):
    """Simple original scene illustrations, drawn with flat shapes."""
    if kind == "kuwait":  # night skyline, helicopter, orange horizon
        d.rectangle([x0, y0, x0 + w, y0 + h], fill=(27, 42, 74))
        d.rectangle([x0, y0 + h - 18, x0 + w, y0 + h], fill=(180, 89, 31))
        d.ellipse([x0 + w - 52, y0 + 8, x0 + w - 26, y0 + 34],
                  fill=(240, 220, 180))
        for bx, bw, bh in [(0, 34, 26), (40, 26, 38), (72, 30, 22),
                           (108, 24, 34), (138, 30, 26), (174, 26, 40),
                           (206, 30, 24), (238, 26, 36), (270, 30, 28)]:
            d.rectangle([x0 + bx, y0 + h - 18 - bh, x0 + bx + bw, y0 + h - 18],
                        fill=(12, 14, 20))
            for wy in range(y0 + h - 18 - bh + 5, y0 + h - 22, 9):
                d.rectangle([x0 + bx + 5, wy, x0 + bx + 9, wy + 4],
                            fill=(240, 200, 90))
        hx, hy = x0 + 78, y0 + 16
        d.ellipse([hx, hy, hx + 52, hy + 16], fill=(8, 8, 10))
        d.polygon([(hx + 50, hy + 6), (hx + 84, hy + 2), (hx + 84, hy + 9),
                   (hx + 50, hy + 11)], fill=(8, 8, 10))
        d.line([(hx - 6, hy - 2), (hx + 58, hy - 2)], fill=(8, 8, 10), width=3)
        d.line([(hx + 14, hy + 16), (hx + 10, hy + 24)], fill=(8, 8, 10), width=2)
        d.line([(hx + 40, hy + 16), (hx + 44, hy + 24)], fill=(8, 8, 10), width=2)
    elif kind == "storm":  # storm night, houses, lightning, moon
        d.rectangle([x0, y0, x0 + w, y0 + h], fill=(38, 48, 66))
        d.ellipse([x0 + 18, y0 + 6, x0 + 48, y0 + 36], fill=(238, 232, 205))
        for sx in range(0, w, 26):
            d.line([(x0 + sx, y0 + 4), (x0 + sx - 6, y0 + 22)],
                   fill=(120, 135, 160), width=1)
        for hx, hw in [(10, 62), (86, 56), (158, 62), (230, 56)]:
            d.rectangle([x0 + hx, y0 + h - 30, x0 + hx + hw, y0 + h],
                        fill=(16, 18, 26))
            d.polygon([(x0 + hx - 4, y0 + h - 30), (x0 + hx + hw / 2, y0 + h - 46),
                       (x0 + hx + hw + 4, y0 + h - 30)], fill=(10, 11, 16))
            d.rectangle([x0 + hx + 12, y0 + h - 22, x0 + hx + 24, y0 + h - 10],
                        fill=(240, 200, 90))
        lx, ly = x0 + w - 58, y0 + 6
        d.polygon([(lx + 14, ly), (lx + 2, ly + 20), (lx + 10, ly + 20),
                   (lx + 2, ly + 42), (lx + 20, ly + 14), (lx + 11, ly + 14),
                   (lx + 22, ly)], fill=(250, 220, 60))
    else:  # brussels: dusk, columned hall, moon
        d.rectangle([x0, y0, x0 + w, y0 + h], fill=(44, 58, 94))
        d.ellipse([x0 + 22, y0 + 8, x0 + 48, y0 + 34], fill=(238, 232, 205))
        d.rectangle([x0 + 8, y0 + h - 30, x0 + w - 8, y0 + h], fill=(214, 196, 150))
        d.rectangle([x0 + 8, y0 + h - 38, x0 + w - 8, y0 + h - 30],
                    fill=(190, 170, 120))
        for cx in range(x0 + 22, x0 + w - 20, 30):
            d.rectangle([cx, y0 + h - 30, cx + 8, y0 + h], fill=(160, 140, 95))
        for sx in range(x0 + 60, x0 + w - 10, 34):
            d.ellipse([sx, y0 + 2, sx + 7, y0 + 9], fill=(250, 220, 60))


# ------------------------------------------------------------ world map
# Coarse continent outlines in (lon, lat); drawn equirectangular.

CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 80),
     (-75, 73), (-65, 60), (-55, 47), (-70, 44), (-75, 35), (-80, 26),
     (-90, 21), (-97, 16), (-105, 20), (-115, 30), (-125, 40), (-125, 49),
     (-140, 60), (-155, 58), (-168, 66)],
    [(-55, 60), (-40, 64), (-30, 70), (-45, 76), (-60, 76), (-58, 70)],
    [(-80, 9), (-75, 11), (-60, 8), (-50, 0), (-40, -5), (-35, -8),
     (-40, -20), (-48, -28), (-55, -35), (-65, -41), (-70, -50), (-73, -54),
     (-70, -30), (-70, -18), (-77, -12), (-80, -5), (-80, 9)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31),
     (35, 28), (43, 12), (51, 11), (48, 0), (40, -10), (35, -18),
     (32, -29), (25, -34), (18, -35), (12, -18), (9, 4), (-8, 5), (-17, 15)],
    [(0, 36), (10, 38), (20, 40), (30, 36), (36, 36), (40, 38), (45, 41),
     (50, 46), (60, 55), (70, 60), (80, 68), (90, 72), (110, 74), (130, 72),
     (150, 70), (170, 67), (178, 65), (170, 60), (160, 55), (150, 59),
     (140, 50), (130, 45), (127, 40), (122, 32), (115, 25), (108, 18),
     (105, 10), (100, 8), (95, 15), (90, 22), (85, 20), (80, 15), (77, 8),
     (72, 20), (66, 25), (60, 25), (57, 26), (52, 28), (48, 29), (43, 12),
     (43, 15), (39, 21), (35, 28), (30, 36), (20, 40), (10, 38), (0, 36)],
    [(113, -22), (114, -30), (115, -35), (125, -32), (130, -32), (135, -35),
     (140, -38), (145, -38), (150, -37), (153, -27), (150, -22), (146, -19),
     (142, -11), (136, -12), (132, -12), (126, -14), (122, -17), (118, -20),
     (113, -22)],
    [(167, -45), (174, -41), (178, -38), (175, -38), (170, -43), (167, -45)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (-1, 51),
     (-5, 50)],
    [(130, 31), (132, 33), (135, 34), (138, 35), (140, 38), (141, 41),
     (143, 43), (141, 44), (140, 40), (137, 37), (133, 35), (130, 33)],
]

# (story number, lon, lat)
# Nudged a few degrees where true positions would collide at this scale
# (Brussels/London, Kyiv/Gaza, Hormuz/Riyadh); the map is schematic.
PINS = [
    (1, 40.0, 33.0), (2, -74.0, 40.7), (3, 6.0, 52.0), (4, 34.5, 29.5),
    (5, 31.0, 54.0), (6, 46.7, 24.7), (7, -0.1, 51.5), (8, 125.8, 39.0),
    (9, 28.2, -25.7), (10, 58.0, 27.5), (11, 174.8, -41.3),
    (12, 67.0, 24.9), (13, 77.2, 28.6),
]

# (lon, lat) scatter for the map strip's island dots
ISLANDS = [(100, 0), (105, -3), (110, -6), (115, -4), (120, 2), (125, -2),
           (95, 12), (100, 8), (104, 2), (115, 8), (122, 12)]


def world_map(d, x0, y0, w, h):
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=SEA, outline=(120, 110, 90))

    def proj(lon, lat):
        return (x0 + (lon + 180) / 360 * w, y0 + (75 - lat) / 130 * h)

    for poly in CONTINENTS:
        d.polygon([proj(lo, la) for lo, la in poly], fill=TAN,
                  outline=(150, 130, 90))
    for lo, la in ISLANDS:
        px, py = proj(lo, la)
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=TAN)
    f = F(SANS_I, 10)
    d.text(proj(-150, 8), "PACIFIC", font=f, fill=(110, 130, 150))
    d.text(proj(-30, 22), "ATLANTIC", font=f, fill=(110, 130, 150))
    d.text(proj(75, -32), "INDIAN", font=f, fill=(110, 130, 150))
    d.text(proj(155, 8), "PACIFIC", font=f, fill=(110, 130, 150))
    for n, lo, la in PINS:
        px, py = proj(lo, la)
        pin(d, px, py, n)

# ------------------------------------------------------------------ build

def build(out_path):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- top bar (0-26)
    d.rectangle([0, 0, W, 26], fill=NAVY)
    d.text((M, 7), TOP_LEFT, font=F(SANS_B, 12), fill=GOLD)
    f_tr = F(SANS_B, 10)
    d.text((W - M - text_w(f_tr, TOP_RIGHT), 8), TOP_RIGHT, font=f_tr,
           fill=(255, 255, 255))

    # ---- masthead (28-80)
    f_mast = F(SERIF, 44)
    d.text(((W - text_w(f_mast, MASTHEAD)) / 2, 30), MASTHEAD, font=f_mast,
           fill=INK)
    d.line([(M, 82), (W - M, 82)], fill=RED, width=2)

    # ---- red kicker (84-106)
    d.rectangle([M, 84, W - M, 106], fill=RED)
    f_kick = F(SANS_B, 13)
    d.text(((W - text_w(f_kick, KICKER)) / 2, 88), KICKER, font=f_kick,
           fill=(255, 255, 255))

    # ---- fields line (108-122)
    f_fld = F(SANS, 11)
    d.text(((W - text_w(f_fld, FIELDS)) / 2, 109), FIELDS, font=f_fld,
           fill=(60, 60, 60))

    # ---- UTC timeline (124-156)
    d.line([(M, 124), (W - M, 124)], fill=HAIR, width=1)
    d.line([(M, 156), (W - M, 156)], fill=HAIR, width=1)
    cell_w = CW / 8
    for i, (t, label) in enumerate(TIMELINE):
        x = M + i * cell_w
        if i:
            d.line([(x, 127), (x, 153)], fill=HAIR, width=1)
        d.text((x + 5, 127), "UTC " + t, font=F(SANS_B, 10), fill=NAVY)
        d.text((x + 5, 141), label, font=F(SANS, 10), fill=INK)

    # ---- map cards + numbers box (158-240)
    card_w, gap = 245, 8
    for i, (place, status, stat, kind) in enumerate(MAP_CARDS):
        x = M + i * (card_w + gap)
        d.rectangle([x, 158, x + card_w, 240], outline=(120, 110, 90), width=1)
        mini_map(d, x + 1, 159, card_w - 2, 48, kind)
        f_pl = F(SANS_B, 11)
        d.text((x + 6, 162), place, font=f_pl, fill=NAVY)
        d.rectangle([x + 6, 162, x + 6 + text_w(f_pl, place) + 6, 177],
                    fill=(255, 255, 255))
        d.text((x + 6, 162), place, font=f_pl, fill=NAVY)
        status_pill(d, x + card_w - 5, 162, status, size=8)
        f_st = F(SANS_B, 16)
        d.text((x + 6, 209), stat, font=f_st, fill=RED)
        d.text((x + 6, 229), "Map drawn for this page",
               font=F(SANS_I, 8), fill=GREY)
    nx = M + 3 * (card_w + gap)
    nw = W - M - nx
    d.rectangle([nx, 158, nx + nw, 240], fill=NAVY)
    d.text((nx + 8, 161), "THE DAY IN NUMBERS", font=F(SANS_B, 11),
           fill=GOLD)
    y = 173
    for big, small in NUMBERS:
        f_b = F(SANS_B, 10)
        d.text((nx + 8, y), big, font=f_b, fill=(255, 255, 255))
        d.text((nx + 8 + text_w(f_b, big) + 5, y), small,
               font=F(SANS, 9), fill=(220, 225, 235))
        y += 10
    assert y <= 241, "numbers box overflow"

    # ---- heroes (242-448)
    hero_w, hgap = 328, 10
    for i, hro in enumerate(HEROES):
        x = M + i * (hero_w + hgap)
        d.rectangle([x, 242, x + hero_w, 448], outline=(120, 110, 90), width=1)
        hero_art(d, x + 1, 243, hero_w - 2, 56, hro["art"])
        # caption band over the art bottom
        f_cap = F(SANS_B, 11)
        cap = {"kuwait": "2 KILLED", "storm": "961,000 DARK",
               "brussels": "2028–34 BUDGET"}[hro["art"]]
        d.rectangle([x + 1, 283, x + hero_w - 1, 299], fill=(0, 0, 0))
        d.text((x + (hero_w - text_w(f_cap, cap)) / 2, 285), cap,
               font=f_cap, fill=GOLD)
        y = 303
        d.text((x + 8, y), hro["place"] + " · " + hro["field"],
               font=F(SANS_B, 10), fill=RED)
        num_disc(d, x + hero_w - 14, y + 8, hro["num"])
        y += 15
        y = draw_wrapped(d, x + 8, y, hro["head"], F(SERIF, 17),
                         hero_w - 16, INK, leading=19, max_lines=2)
        y += 2
        y = draw_wrapped(d, x + 8, y, hro["body"], F(SANS, 11),
                         hero_w - 16, (40, 40, 40), leading=13, max_lines=4)
        y += 2
        y = draw_wrapped(d, x + 8, y, "WHY IT MATTERS: " + hro["why"],
                         F(SANS_B, 10), hero_w - 16, RED_D, leading=12,
                         max_lines=2)
        assert y <= 434, f"hero {hro['num']} text overflow y={y}"
        d.text((x + 8, 434), "Source: " + hro["source"],
               font=F(SANS, 9), fill=GREY)
        status_pill(d, x + hero_w - 6, 432, hro["status"], size=8)

    # ---- small cards (450-620): 2 rows x 5
    sc_w, sc_gap, sc_h, sc_vgap = 197, 4, 82, 6
    for i, c in enumerate(SMALL):
        row, col = divmod(i, 5)
        x = M + col * (sc_w + sc_gap)
        y0 = 450 + row * (sc_h + sc_vgap)
        d.rectangle([x, y0, x + sc_w, y0 + sc_h], outline=(120, 110, 90),
                    width=1)
        d.rectangle([x, y0, x + sc_w, y0 + 15], fill=NAVY)
        f_band = F(SANS_B, 9)
        d.text((x + 5, y0 + 3), c["band"], font=f_band, fill=GOLD)
        y = y0 + 18
        y = draw_wrapped(d, x + 5, y, c["head"], F(SANS_B, 11), sc_w - 10,
                         INK, leading=12, max_lines=2)
        y = draw_wrapped(d, x + 5, y + 1, c["body"], F(SANS, 9), sc_w - 10,
                         (40, 40, 40), leading=11, max_lines=3)
        assert y <= y0 + sc_h - 13, f"small card {c['num']} overflow y={y}"
        d.text((x + 5, y0 + sc_h - 12), "Source: " + c["source"],
               font=F(SANS, 8), fill=GREY)
        status_pill(d, x + sc_w - 4, y0 + sc_h - 13, c["status"], size=7)

    # ---- WHERE IT HAPPENED header (622-638) + map (640-712) + legend
    d.text((M, 622), "WHERE IT HAPPENED", font=F(SANS_B, 13), fill=NAVY)
    f_wh = F(SANS, 10)
    note = "numbered pins mark stories 1–13 above"
    d.text((W - M - text_w(f_wh, note), 624), note, font=f_wh, fill=GREY)
    world_map(d, M, 640, CW, 72)
    lx, ly = M, 716
    for name, col in REGIONS:
        d.ellipse([lx, ly + 1, lx + 8, ly + 9], fill=col)
        f_lg = F(SANS, 10)
        d.text((lx + 11, ly), name, font=f_lg, fill=INK)
        lx += 11 + text_w(f_lg, name) + 14
    assert lx <= W - M, "legend overflow"

    # ---- ALSO header (730-750)
    d.text((M, 726), "ALSO ON FRIDAY 27 NOVEMBER", font=F(SANS_B, 13),
           fill=NAVY)
    d.line([(M, 744), (W - M, 744)], fill=HAIR, width=1)

    # ---- ALSO rows (752-896): 3 columns x 9 rows, 16 px each.
    # Auto-fit the condensed type so the longest line (item 39) fits.
    col_w = CW / 3
    rows_top, row_h, n_rows = 748, 16, 9

    def also_line(n, city, head, src, f_num, f_txt):
        return (f"{n}  {city} — {head} ({src})", f_num, f_txt)

    def also_widths(size):
        f_num = F(COND_B, size)
        f_txt = F(COND, size)
        worst = 0
        for n, city, _reg, head, src in ALSO:
            wdt = (text_w(f_num, str(n)) + 4
                   + 8  # region dot + gap
                   + text_w(f_txt, f"{city} — {head} ({src})"))
            worst = max(worst, wdt)
        return worst, f_num, f_txt

    also_size = None
    for size in (12, 11.5, 11, 10.5, 10):
        worst, f_num, f_txt = also_widths(size)
        if worst <= col_w - 6:
            also_size = size
            break
    assert also_size is not None, "no ALSO size fits"
    print(f"ALSO size {also_size}: longest row {worst:.1f}px "
          f"vs column {col_w - 6:.1f}px")
    for ci in range(3):
        x = M + ci * col_w
        for ri in range(n_rows):
            n, city, reg, head, src = ALSO[ci * n_rows + ri]
            y = rows_top + ri * row_h
            f_num = F(COND_B, also_size)
            f_txt = F(COND, also_size)
            d.text((x + 2, y), str(n), font=f_num, fill=RED)
            nx2 = x + 2 + text_w(f_num, str(n)) + 4
            d.ellipse([nx2, y + 4, nx2 + 7, y + 11], fill=REGION[reg])
            d.text((nx2 + 10, y), f"{city} — {head} ({src})", font=f_txt,
                   fill=INK)
    also_bottom = rows_top + n_rows * row_h
    assert also_bottom == 892, also_bottom

    # ---- DATE CHECK red box (904-986): 8 px clear gap below ALSO.
    dc_top, dc_bottom = 900, 990
    assert dc_top - also_bottom >= 6, "DATE CHECK gap < 6px"
    d.rectangle([M, dc_top, W - M, dc_bottom], outline=RED, width=2)
    f_dc = F(SANS, 11)
    f_dc_b = F(SANS_B, 11)
    y = dc_top + 6
    d.text((M + 8, y), "DATE CHECK", font=F(SANS_B, 12), fill=RED)
    x_txt = M + 8 + text_w(F(SANS_B, 12), "DATE CHECK") + 10
    y = draw_wrapped(d, x_txt, y, DATE_INTRO, f_dc, W - M - 8 - x_txt,
                     INK, leading=13, max_lines=1)
    y = dc_top + 20
    y = draw_wrapped(d, M + 8, y, DATE_LEFT, f_dc, CW - 16, INK,
                     leading=12)
    y = draw_wrapped(d, M + 8, y + 1, DATE_SURE, f_dc, CW - 16, INK,
                     leading=12)
    y = draw_wrapped(d, M + 8, y + 1, DATE_SRC, f_dc, CW - 16, INK,
                     leading=12)
    assert y <= dc_bottom - 4, f"DATE CHECK overflow: text ends y={y}"
    print(f"DATE CHECK text ends y={y}, box bottom {dc_bottom}")

    # ---- footer (992-1008)
    f_ft = F(SANS_I, 10)
    d.text(((W - text_w(f_ft, FOOTER)) / 2, 996), FOOTER, font=f_ft,
           fill=GREY)
    assert 996 + 12 <= 1014, "footer overflow"

    img.save(out_path, "PNG")
    print(f"saved {out_path}  ALSO size={also_size}")
    return {"also_size": also_size, "also_bottom": also_bottom,
            "datecheck_top": dc_top, "datecheck_bottom": dc_bottom}


if __name__ == "__main__":
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    build(os.path.join(out_dir, "entry.png"))
