#!/usr/bin/env python3
"""The World in One Day - Friday 4 December 2026.

A deterministic, standard-library-only broadsheet renderer.
It paints a 1024x1024 PNG on its own pixel canvas using a small
hand-drawn 5x7 bitmap typeface defined below, then writes the
picture with a minimal PNG encoder.  No network, no clock and
no randomness are used, so two runs produce identical bytes.
"""
import os
import struct
import zlib

WIDTH = 1024
HEIGHT = 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 241, 227)
INK = (26, 24, 20)
FAINT = (96, 88, 72)
RULE = (38, 34, 28)
RED = (168, 38, 32)
BLUE = (34, 78, 138)
TEAL = (20, 110, 104)
GOLD = (196, 138, 30)
SKY = (168, 205, 228)
SMOKE = (120, 116, 108)
FLAME = (232, 110, 34)
PALE = (238, 228, 199)
CARD = (255, 252, 242)


class Canvas:
    """A flat RGB pixel buffer with simple drawing primitives."""

    def __init__(self, w, h, colour):
        self.w = w
        self.h = h
        self.px = bytearray(colour) * (w * h)

    def set(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(colour)

    def rect(self, x, y, w, h, colour):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, colour)

    def frame(self, x, y, w, h, colour, t=2):
        self.rect(x, y, w, t, colour)
        self.rect(x, y + h - t, w, t, colour)
        self.rect(x, y, t, h, colour)
        self.rect(x + w - t, y, t, h, colour)

    def hline(self, x, y, w, colour, t=1):
        self.rect(x, y, w, t, colour)

    def vline(self, x, y, h, colour, t=1):
        self.rect(x, y, t, h, colour)

    def line(self, x0, y0, x1, y1, colour, t=1):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            x = x0 + (x1 - x0) * s // steps
            y = y0 + (y1 - y0) * s // steps
            self.rect(x, y, t, t, colour)

    def disc(self, cx, cy, r, colour):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, colour)

    def ring(self, cx, cy, r, colour, t=2):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if (r - t) ** 2 < d <= r * r:
                    self.set(xx, yy, colour)

    def tri(self, x0, y0, x1, y1, x2, y2, colour):
        lo_x, hi_x = min(x0, x1, x2), max(x0, x1, x2)
        lo_y, hi_y = min(y0, y1, y2), max(y0, y1, y2)
        for yy in range(lo_y, hi_y + 1):
            for xx in range(lo_x, hi_x + 1):
                d0 = (xx - x1) * (y0 - y1) - (x0 - x1) * (yy - y1)
                d1 = (xx - x2) * (y1 - y2) - (x1 - x2) * (yy - y2)
                d2 = (xx - x0) * (y2 - y0) - (x2 - x0) * (yy - y0)
                if (d0 >= 0 and d1 >= 0 and d2 >= 0) or (
                        d0 <= 0 and d1 <= 0 and d2 <= 0):
                    self.set(xx, yy, colour)


def save_png(canvas, path):
    """Write the canvas as an 8-bit RGB PNG using only zlib/struct."""
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)


# ------------------------------------------------------- 5x7 bitmap type
# Each glyph is seven rows of five bits, drawn by hand for this entry.
FONT = {
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1C, 0x12, 0x11, 0x11, 0x11, 0x12, 0x1C),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    "X": (0x11, 0x0A, 0x04, 0x04, 0x04, 0x0A, 0x11),
    "Y": (0x11, 0x0A, 0x04, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x08, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    ".": (0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C),
    ",": (0x00, 0x00, 0x00, 0x00, 0x0C, 0x04, 0x08),
    "'": (0x04, 0x04, 0x08, 0x00, 0x00, 0x00, 0x00),
    "-": (0x00, 0x00, 0x00, 0x0E, 0x00, 0x00, 0x00),
    ":": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x0C, 0x00),
    ";": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x04, 0x08),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x00, 0x04),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    "%": (0x18, 0x19, 0x02, 0x04, 0x08, 0x13, 0x03),
    "/": (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "+": (0x00, 0x04, 0x04, 0x1F, 0x04, 0x04, 0x00),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "*": (0x00, 0x15, 0x0E, 0x1F, 0x0E, 0x15, 0x00),
    '"': (0x0A, 0x0A, 0x0A, 0x00, 0x00, 0x00, 0x00),
    " ": (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00),
}


def draw_char(cv, x, y, ch, scale, colour):
    glyph = FONT.get(ch.upper(), FONT[" "])
    for row in range(7):
        bits = glyph[row]
        for col in range(5):
            if bits & (1 << (4 - col)):
                cv.rect(x + col * scale, y + row * scale, scale, scale, colour)


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def draw_text(cv, x, y, text, scale, colour):
    cx = x
    for ch in text:
        draw_char(cv, cx, y, ch, scale, colour)
        cx += 6 * scale
    return cx


def draw_centered(cv, y, text, scale, colour, cx=512):
    draw_text(cv, cx - text_width(text, scale) // 2, y, text, scale, colour)


def wrap(text, scale, max_w):
    """Greedy word wrap for the bitmap type; returns a list of lines."""
    words = text.split()
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def paragraph(cv, x, y, text, scale, colour, max_w, leading):
    for line in wrap(text, scale, max_w):
        draw_text(cv, x, y, line, scale, colour)
        y += leading
    return y


# ------------------------------------------------------------- the news
# Every item below was reported on Friday 4 December 2026; wording is
# this entry's own summary of the day's reporting (see SOURCES.md).
LEADS = [
    {
        "kicker": "UKRAINE - WAR",
        "head": "MISSILE HITS KYIV",
        "head2": "SHOPPING CENTRE",
        "body": ("A Russian missile struck the roof of a shopping "
                 "centre in Kyiv's Obolon district, killing four "
                 "people and setting it ablaze. Third straight day "
                 "of strikes on the capital; 25 died across Ukraine."),
        "scene": "kyiv",
    },
    {
        "kicker": "USA - TECHNOLOGY",
        "head": "HUANG TO SENATE",
        "head2": "CHIPS SMUGGLED",
        "body": ("Nvidia chief Jensen Huang told a Senate panel he "
                 "believes some of the firm's AI chips were smuggled "
                 "into China. Senators pressed him on export controls "
                 "and a suspected spy case in his circle."),
        "scene": "chip",
    },
    {
        "kicker": "CLIMATE - GLOBAL",
        "head": "RECORD EL NINO",
        "head2": "STRONGEST EVER",
        "body": ("The UN weather agency says this El Nino is the "
                 "strongest since records began in 1950. It peaks in "
                 "December-January, runs into 2027, and is fuelling "
                 "storms from California to Argentina."),
        "scene": "elnino",
    },
]

CARDS = [
    ("IRAN - HORMUZ", "TANKERS HIT MINES",
     "Tehran says more tankers struck sea mines in the Strait of "
     "Hormuz as the US blockade of the waterway continues.", "ship"),
    ("MARKETS - CRYPTO", "BITCOIN NEAR $50,000",
     "Bitcoin slid to its lowest since August 2024 after the NSA and "
     "big tech firms urged a shift to quantum-safe encryption.", "coin"),
    ("USA - BUSINESS", "BUFFETT DIES AT 96",
     "Warren Buffett, Berkshire Hathaway's longtime chief, has died "
     "at 96. Tributes poured in; analysts ask what comes next.", "tie"),
    ("CHINA - SPORT", "SWIM WORLD RECORD",
     "Zhang Zhanshuo broke the 400m freestyle world record at the "
     "short-course worlds in Beijing; Tang Qianting won gold too.", "wave"),
]

WIRE = [
    ("NATO", "Rubio tells allies Russia is not serious about peace; "
             "Moscow warns Poland over downing its missiles."),
    ("USA", "Trump denies any plan to replace Defence Secretary "
            "Hegseth and vows to settle the clash with Iran."),
    ("ISRAEL", "Opposition leader Eisenkot bids to form a government "
               "as Bennett's camp splits ahead of a Sunday deadline."),
    ("SYRIA", "Navy chief among officers killed in Saudi Arabia; "
              "Riyadh cites a drill accident, Damascus blames Houthis."),
    ("VATICAN", "Church panel faults orders for gaslighting abuse "
                "victims and flags an exploding caseload."),
    ("MERCOSUR", "Milei and Lula meet at a tense summit in Uruguay "
                 "as Argentina pushes its own bilateral trade deals."),
    ("N KOREA", "Kim Jong Un ends his China state visit; Rubio says "
                "Trump is open to a meeting, but not eager."),
    ("USA", "Senate passes, unanimously, a bill to force release of "
            "more Epstein files; it now goes to Trump."),
    ("INDIA", "Parliament passes women's reservation bills; the Rajya "
              "Sabha backed the amendment 177 votes to 65."),
    ("SUDAN", "The UAE quits the international Quad working on the "
              "Sudan war, citing differences over the path to peace."),
    ("HORN OF AFRICA", "UN chief Guterres appeals for $2.8 billion "
                       "to fight famine risk in the Horn of Africa."),
    ("TURKIYE", "A magnitude 5.5 earthquake strikes Corum province "
                "in the country's central region."),
    ("BANGLADESH", "Asian Development Bank approves a $350 million "
                   "package for modern, inclusive schooling."),
    ("NEPAL", "Flood death toll is revised to 5,366 as Kathmandu "
              "unveils its Valley Vision 2040 plan."),
    ("CHESS", "World champion Gukesh of India draws game seven with "
              "Uzbekistan's Sindarov in Geneva."),
    ("SWEDEN", "PM Kristersson signals Sweden wants to keep deepening "
               "its strategic partnership with India."),
    ("EUROPEAN UNION", "Vodafone wins 433 million euros of EU funding "
                       "toward cross-border digital networks."),
    ("INDIA", "Scientist Jagannath Nayak takes charge as chairman of "
              "the DRDO defence research agency."),
]

NUMBERS = [
    ("$2.8BN", "UN APPEAL FOR THE HORN OF AFRICA"),
    ("5.5", "QUAKE MAGNITUDE IN CORUM, TURKIYE"),
    ("$350M", "ADB EDUCATION PACKAGE, BANGLADESH"),
    ("EUR433M", "VODAFONE EU NETWORK FUNDING"),
    ("5,366", "REVISED NEPAL FLOOD DEATH TOLL"),
    ("177-65", "RAJYA SABHA VOTE ON REFORM"),
]

REGIONS = ["EUROPE", "ASIA", "AFRICA", "NORTH AMERICA",
           "SOUTH AMERICA"]

DATE_CHECK = [
    "3 DEC - Russia summoned the British and French ambassadors over "
    "a disputed call transcript London calls fake.",
    "3 DEC - The Inter-American Commission condemned the murder of "
    "journalist Tomas Beltran; reported today, it happened earlier.",
]


# ------------------------------------------------------------- pictures
def scene_kyiv(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    cv.rect(x, y + h - 12, w, 12, SMOKE)
    # two tower blocks, kept inside the picture box
    cv.rect(x + 16, y + 26, 46, h - 38, (214, 205, 178))
    cv.rect(x + w - 62, y + 18, 46, h - 30, (198, 188, 162))
    for r in range(4):
        for c in range(2):
            cv.rect(x + 25 + c * 16, y + 34 + r * 13, 8, 8, BLUE)
            cv.rect(x + w - 53 + c * 16, y + 26 + r * 13, 8, 8, BLUE)
    # the shopping centre, its roof hit
    cv.rect(x + 84, y + h - 44, w - 168, 32, (240, 234, 214))
    cv.tri(x + 84, y + h - 44, x + w - 84, y + h - 44,
           x + w // 2, y + h - 66, RED)
    # flames and a smoke plume, inside the box
    cv.disc(x + w // 2, y + h - 70, 8, FLAME)
    cv.disc(x + w // 2 - 8, y + h - 64, 5, GOLD)
    cv.disc(x + w // 2 + 34, y + 16, 10, SMOKE)
    cv.disc(x + w // 2 + 50, y + 11, 7, SMOKE)


def scene_chip(cv, x, y, w, h):
    cv.rect(x, y, w, h, (24, 34, 52))
    cx, cy, s = x + w // 2, y + h // 2, 62
    cv.rect(cx - s // 2, cy - s // 2, s, s, TEAL)
    cv.rect(cx - s // 4, cy - s // 4, s // 2, s // 2, GOLD)
    for i in range(6):
        px = cx - s // 2 + 5 + i * 11
        cv.vline(px, cy - s // 2 - 13, 13, GOLD, 3)
        cv.vline(px, cy + s // 2, 13, GOLD, 3)
        py = cy - s // 2 + 5 + i * 11
        cv.hline(cx - s // 2 - 13, py, 13, GOLD, 3)
        cv.hline(cx + s // 2, py, 13, GOLD, 3)
    cv.hline(x + 14, y + h - 18, w - 28, TEAL, 2)


def scene_elnino(cv, x, y, w, h):
    cv.rect(x, y, w, h, (250, 226, 170))
    cv.disc(x + 58, y + 46, 26, FLAME)
    cv.ring(x + 58, y + 46, 34, GOLD, 3)
    # heat waves over a wavy sea
    for i, off in enumerate((0, 16, 32)):
        yy = y + h - 62 + off
        for xx in range(x + 10, x + w - 26, 24):
            cv.line(xx, yy, xx + 12, yy - 8, BLUE, 3)
            cv.line(xx + 12, yy - 8, xx + 24, yy, BLUE, 3)
    cv.rect(x, y + h - 12, w, 12, BLUE)


def scene_icon(cv, kind, x, y):
    if kind == "ship":
        cv.tri(x, y + 26, x + 62, y + 26, x + 50, y + 40, RED)
        cv.rect(x + 22, y + 8, 22, 18, INK)
        cv.vline(x + 10, y, 26, INK, 3)
    elif kind == "coin":
        cv.disc(x + 26, y + 20, 20, GOLD)
        draw_text(cv, x + 19, y + 6, "B", 4, PAPER)
    elif kind == "tie":
        cv.tri(x + 26, y, x + 38, y + 12, x + 30, y + 20, BLUE)
        cv.tri(x + 30, y + 18, x + 40, y + 40, x + 22, y + 40, BLUE)
    else:  # wave
        for off in (0, 14, 28):
            for xx in range(x, x + 48, 16):
                cv.line(xx, y + off + 8, xx + 8, y + off, TEAL, 3)
                cv.line(xx + 8, y + off, xx + 16, y + off + 8, TEAL, 3)


# -------------------------------------------------------------- layout
def masthead(cv):
    cv.rect(0, 0, WIDTH, 118, INK)
    draw_centered(cv, 16, "THE WORLD IN ONE DAY", 7, PAPER)
    draw_centered(cv, 74, "FRIDAY  4  DECEMBER  2026", 4, GOLD)
    cv.rect(0, 118, WIDTH, 5, RED)
    draw_text(cv, 18, 130, "25 STORIES - 20+ COUNTRIES - 5 CONTINENTS",
              2, FAINT)
    draw_text(cv, 724, 130, "ONE PAGE - NO PHOTOS", 2, FAINT)


def lead_panel(cv, x, story):
    w, y, h = 328, 152, 252
    cv.rect(x, y, w, h, CARD)
    cv.frame(x, y, w, h, RULE, 2)
    draw_text(cv, x + 12, y + 10, story["kicker"], 2, RED)
    if story["scene"] == "kyiv":
        scene_kyiv(cv, x + 12, y + 34, w - 24, 92)
    elif story["scene"] == "chip":
        scene_chip(cv, x + 12, y + 34, w - 24, 92)
    else:
        scene_elnino(cv, x + 12, y + 34, w - 24, 92)
    draw_text(cv, x + 12, y + 136, story["head"], 3, INK)
    draw_text(cv, x + 12, y + 160, story["head2"], 3, INK)
    paragraph(cv, x + 12, y + 186, story["body"], 1, INK, w - 24, 10)


def card(cv, x, item):
    kicker, head, body, icon = item
    w, y, h = 244, 420, 148
    cv.rect(x, y, w, h, CARD)
    cv.frame(x, y, w, h, RULE, 2)
    scene_icon(cv, icon, x + 12, y + 10)
    draw_text(cv, x + 84, y + 14, kicker, 1, RED)
    for i, line in enumerate(wrap(head, 2, w - 96)):
        draw_text(cv, x + 84, y + 30 + i * 17, line, 2, INK)
    paragraph(cv, x + 12, y + 66, body, 1, INK, w - 24, 11)


def numbers_strip(cv):
    y = 580
    cv.rect(12, y, WIDTH - 24, 60, INK)
    draw_text(cv, 24, y + 5, "BY THE NUMBERS", 2, GOLD)
    x = 24
    for value, label in NUMBERS:
        draw_text(cv, x, y + 24, value, 2, PAPER)
        for i, line in enumerate(wrap(label, 1, 150)[:2]):
            draw_text(cv, x, y + 40 + i * 9, line, 1, (200, 192, 168))
        x += 164
        if x < WIDTH - 30:
            cv.vline(x - 8, y + 22, 34, FAINT, 1)


def wire(cv):
    y = 652
    draw_text(cv, 12, y, "THE WIRE - 18 BRIEFS FROM AROUND THE WORLD",
              3, INK)
    cv.hline(12, y + 26, WIDTH - 24, RULE, 2)
    col_w = 492
    for idx, (tag, body) in enumerate(WIRE):
        col = 0 if idx < 9 else 1
        row = idx % 9
        x = 12 + col * (col_w + 16)
        yy = y + 34 + row * 26
        draw_text(cv, x, yy, "%02d" % (idx + 4), 1, RED)
        draw_text(cv, x + 22, yy, tag, 1, BLUE)
        lines = wrap(body, 1, col_w - 22)
        for i, line in enumerate(lines[:2]):
            draw_text(cv, x + 22, yy + 9 + i * 9, line, 1, INK)


def footer(cv):
    y = 928
    # region chips
    x = 12
    draw_text(cv, x, y + 2, "REGIONS:", 1, FAINT)
    x += 52
    for name in REGIONS:
        w = text_width(name, 1) + 12
        cv.frame(x, y - 2, w, 16, TEAL, 1)
        draw_text(cv, x + 6, y + 2, name, 1, TEAL)
        x += w + 8
    # date check box
    by = 950
    cv.rect(12, by, WIDTH - 24, 54, PALE)
    cv.frame(12, by, WIDTH - 24, 54, GOLD, 2)
    draw_text(cv, 24, by + 7, "DATE CHECK - NOT 4 DECEMBER NEWS:", 2, RED)
    for i, line in enumerate(DATE_CHECK):
        draw_text(cv, 24, by + 28 + i * 11, line, 1, INK)


def render():
    cv = Canvas(WIDTH, HEIGHT, PAPER)
    masthead(cv)
    for i, story in enumerate(LEADS):
        lead_panel(cv, 12 + i * 340, story)
    for i, item in enumerate(CARDS):
        card(cv, 12 + i * 253, item)
    numbers_strip(cv)
    wire(cv)
    footer(cv)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "entry.png")
    elif os.path.isdir("/output"):
        path = "/output/entry.png"
    else:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "entry.png")
    save_png(render(), path)
    print("wrote", path)


if __name__ == "__main__":
    main()
