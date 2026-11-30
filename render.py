#!/usr/bin/env python3
"""Render news-image-20261129 v1 front page. Written from scratch with Pillow."""
from PIL import Image, ImageDraw, ImageFont
import textwrap, os

W = H = 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def F(path, size):
    return ImageFont.truetype(path, size)

NAVY = (13, 27, 62); RED = (178, 24, 43); INK = (20, 20, 20); GREY = (90, 90, 90)
CREAM = (250, 247, 240); WHITE = (255, 255, 255); RULE = (200, 195, 185)
BADGE = {"CONFIRMED": (21, 128, 61), "OFFICIAL": (29, 78, 216), "REPORTED": (217, 119, 6),
         "CLAIM": (190, 18, 60), "TODAY": (124, 58, 237), "VOTING": (124, 58, 237)}

img = Image.new("RGB", (W, H), CREAM)
d = ImageDraw.Draw(img)

def tw(text, font):
    return d.textbbox((0, 0), text, font=font)[2]

def wrap(text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if tw(t, font) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def para(x, y, text, font, maxw, color=INK, lh=None, maxlines=None):
    lh = lh or int(font.size * 1.18)
    lines = wrap(text, font, maxw)
    if maxlines: lines = lines[:maxlines]
    for ln in lines:
        d.text((x, y), ln, font=font, fill=color); y += lh
    return y

def disc(cx, cy, r, num, color):
    d.ellipse([cx-r, cy-r, cx+r, cy+r], fill=color, outline=WHITE, width=2)
    f = F(SANS_B, 13 if num < 10 else 11)
    t = str(num); d.text((cx - tw(t, f)/2, cy - 8), t, font=f, fill=WHITE)

def badge(x, y, label):
    f = F(SANS_B, 10); w = tw(label, f) + 10
    d.rounded_rectangle([x, y, x+w, y+16], radius=4, fill=BADGE[label])
    d.text((x+5, y+2), label, font=f, fill=WHITE)
    return x + w + 6

DISC_COLORS = [(220,38,38),(234,88,12),(202,138,4),(101,163,13),(5,150,105),(13,148,136),
               (37,99,235),(124,58,237),(192,38,211),(219,39,119),(120,53,15),(15,118,110),(75,85,99)]

# ---------- masthead ----------
d.rectangle([0, 0, W, 82], fill=NAVY)
f_date = F(SERIF_B, 40)
d.text((18, 8), "Sunday 29 November 2026", font=f_date, fill=WHITE)
f_sub = F(SANS_B, 14)
d.text((20, 56), "THE WORLD IN ONE PAGE  ·  40 STORIES  ·  10 REGIONS", font=f_sub, fill=(250, 204, 21))
f_ed = F(SANS, 11)
d.text((W-18-tw("Edition of Sunday, UTC day", f_ed), 56), "Edition of Sunday, UTC day", font=f_ed, fill=(200, 210, 240))

# ---------- stat band ----------
stats = [("38.7M", "SPAIN VOTERS"), ("7,434,677", "TAIWAN YES VOTES"), ("11 of 22", "KMT LOCAL POSTS"),
         ("10·110", "KUNAR DEAD·HURT"), ("21", "MYANMAR WEDDING DEAD"), ("5.0", "LOS ANGELES QUAKE")]
d.rectangle([0, 82, W, 150], fill=WHITE)
d.line([0, 149, W, 149], fill=RULE, width=1)
sw = W // 6
for i, (num, lab) in enumerate(stats):
    x = i * sw
    if i: d.line([x, 90, x, 142], fill=RULE, width=1)
    fn = F(SANS_B, 26 if len(num) <= 4 else 21)
    d.text((x + (sw - tw(num, fn))/2, 92), num, font=fn, fill=RED if i == 0 else NAVY)
    fl = F(SANS_B, 9)
    d.text((x + (sw - tw(lab, fl))/2, 126), lab, font=fl, fill=GREY)

# ---------- chips + UTC strip ----------
regions = ["EUROPE", "MIDEAST", "E. ASIA", "SE ASIA", "S. ASIA", "EURASIA WAR", "OCEANIA", "AMERICAS", "GULF", "WORLD"]
x = 14; y = 156
fc = F(SANS_B, 10)
for r in regions:
    w = tw(r, fc) + 14
    d.rounded_rectangle([x, y, x+w, y+18], radius=9, fill=NAVY)
    d.text((x+7, y+3), r, font=fc, fill=WHITE); x += w + 6
d.rectangle([0, 180, W, 200], fill=(254, 243, 199))
fu = F(SANS_B, 11)
d.text((14, 184), "SUNDAY IN UTC:  Taipei count 00:20 · Kamchatka M6.7 13:15 Sat UTC (Sun local) · Spain polls 08:00–19:00 GMT · Cygnus launch 15:47 GMT", font=fu, fill=(120, 53, 15))

# ---------- scene painters (simple, clear shapes; short labels only) ----------
def scene_spain(x, y, w, h):
    d.rectangle([x, y, x+w, y+h], fill=(255, 237, 213))
    d.rectangle([x, y+h-18, x+w, y+h], fill=(180, 83, 9))
    for i in range(5):  # ballot boxes
        bx = x + 14 + i * ((w-28)//5)
        d.rounded_rectangle([bx, y+h-46, bx+34, y+h-18], radius=3, fill=WHITE, outline=NAVY, width=2)
        d.rectangle([bx+8, y+h-58, bx+26, y+h-46], fill=WHITE, outline=NAVY, width=1)
    d.ellipse([x+w-52, y+8, x+w-16, y+44], fill=(250, 204, 21), outline=(217, 119, 6), width=2)
    d.text((x+w-88, y+h-34), "350", font=F(SANS_B, 12), fill=WHITE)

def scene_hormuz(x, y, w, h):
    d.rectangle([x, y, x+w, y+h], fill=(30, 41, 59))
    d.rectangle([x, y+h-26, x+w, y+h], fill=(14, 116, 144))
    for i in range(8):  # waves
        wx = x + 6 + i * (w//8)
        d.arc([wx, y+h-30, wx+22, y+h-12], 0, 180, fill=(186, 230, 253), width=2)
    # tanker hull
    d.polygon([(x+30, y+h-26), (x+w-60, y+h-26), (x+w-78, y+h-44), (x+48, y+h-44)], fill=(71, 85, 105))
    d.rectangle([x+70, y+h-62, x+110, y+h-44], fill=(100, 116, 139))
    # flames
    for fx in (x+120, x+150, x+180):
        d.polygon([(fx, y+h-44), (fx+8, y+h-72), (fx+16, y+h-44)], fill=(249, 115, 22))
        d.polygon([(fx+4, y+h-44), (fx+8, y+h-60), (fx+12, y+h-44)], fill=(250, 204, 21))
    d.text((x+w-96, y+8), "2 TANKERS?", font=F(SANS_B, 11), fill=(254, 215, 170))

def scene_taiwan(x, y, w, h):
    d.rectangle([x, y, x+w, y+h], fill=(220, 252, 231))
    # 22 seat boxes: 11 blue, 10 green, 1 grey
    cols = [(37, 99, 235)]*11 + [(22, 163, 74)]*10 + [(156, 163, 175)]
    bw = (w - 20) // 11
    for i, c in enumerate(cols):
        bx = x + 10 + (i % 11) * bw; by = y + 26 + (i // 11) * 26
        d.rounded_rectangle([bx, by, bx+bw-4, by+20], radius=3, fill=c)
    # cooling tower
    d.polygon([(x+w-56, y+h-6), (x+w-46, y+h-38), (x+w-22, y+h-38), (x+w-12, y+h-6)], fill=(100, 116, 139))
    d.ellipse([x+w-50, y+h-52, x+w-18, y+h-36], fill=(226, 232, 240))
    pass  # seat grid speaks for itself; dek carries the nuclear result

def scene_generic(kind, x, y, w, h):
    bg = {"vote": (219,234,254), "talk": (254,243,199), "blast": (254,226,226), "strike": (241,245,249),
          "funeral": (237,233,254), "missile": (255,237,213), "drone": (224,242,254), "quake": (254,249,195),
          "swiss": (254,226,226), "tennis": (220,252,231)}[kind]
    d.rectangle([x, y, x+w, y+h], fill=bg)
    if kind == "vote":
        d.rounded_rectangle([x+w//2-26, y+16, x+w//2+26, y+h-12], radius=4, fill=WHITE, outline=NAVY, width=2)
        d.text((x+w//2-10, y+30), "✓", font=F(SANS_B, 26), fill=NAVY)
    elif kind == "talk":
        for cx in (x+36, x+w-36):
            d.ellipse([cx-11, y+8, cx+11, y+30], fill=(254, 215, 170), outline=INK, width=1)
            d.rectangle([cx-13, y+30, cx+13, y+h-6], fill=NAVY)
        d.text((x+w//2-7, y+14), "?", font=F(SANS_B, 18), fill=RED)
    elif kind == "blast":
        d.polygon([(x+w//2, y+8), (x+w//2+10, y+30), (x+w-14, y+34), (x+w//2+12, y+46), (x+w//2+16, y+h-6),
                   (x+w//2, y+h-22), (x+w//2-16, y+h-6), (x+w//2-12, y+46), (x+14, y+34), (x+w//2-10, y+30)], fill=(249,115,22))
        d.rectangle([x+16, y+h-14, x+w-16, y+h-6], fill=(120,53,15))
    elif kind == "strike":
        d.polygon([(x+16, y+16), (x+52, y+24), (x+40, y+34), (x+52, y+44), (x+16, y+38)], fill=(71,85,105))
        d.line([x+50, y+30, x+w-30, y+h-16], fill=RED, width=3)
        d.ellipse([x+w-44, y+h-30, x+w-16, y+h-6], fill=(249,115,22))
    elif kind == "funeral":
        d.rectangle([x+w//2-8, y+10, x+w//2+8, y+h-10], fill=RED)
        d.rectangle([x+w//2-24, y+22, x+w//2+24, y+36], fill=RED)
        d.text((x+w//2-14, y+h-24), "17", font=F(SANS_B, 16), fill=NAVY)
    elif kind == "missile":
        d.polygon([(x+20, y+h-12), (x+w-34, y+18), (x+w-20, y+26), (x+34, y+h-6)], fill=(100,116,139))
        d.ellipse([x+w-40, y+8, x+w-14, y+34], fill=(249,115,22))
    elif kind == "drone":
        for dx, dy in [(30, 22), (70, 14), (110, 26), (150, 16)]:
            cx, cy = x+dx, y+dy
            d.line([cx-12, cy-8, cx+12, cy+8], fill=NAVY, width=2); d.line([cx-12, cy+8, cx+12, cy-8], fill=NAVY, width=2)
            d.ellipse([cx-4, cy-4, cx+4, cy+4], fill=RED)
        d.rectangle([x+14, y+h-18, x+w-14, y+h-8], fill=(100,116,139))
    elif kind == "quake":
        pts = [(x+10, y+h-14)]
        for i in range(1, 9):
            pts.append((x+10+i*(w-20)//8, y+h-14 - (26 if i % 2 else 4) - (14 if i == 4 else 0)))
        d.line(pts, fill=RED, width=3)
        d.text((x+10, y+8), "M5.0", font=F(SANS_B, 14), fill=NAVY)
    elif kind == "swiss":
        d.rectangle([x+w//2-22, y+10, x+w//2+22, y+h-10], fill=(220,38,38))
        d.rectangle([x+w//2-6, y+18, x+w//2+6, y+h-18], fill=WHITE)
        d.rectangle([x+w//2-16, y+26, x+w//2+16, y+38], fill=WHITE)
    elif kind == "tennis":
        d.rectangle([x+12, y+12, x+w-12, y+h-12], fill=(22,163,74), outline=WHITE, width=2)
        d.line([x+w//2, y+12, x+w//2, y+h-12], fill=WHITE, width=2)
        d.ellipse([x+w-46, y+20, x+w-28, y+38], fill=(250,204,21), outline=INK, width=1)
        d.text((x+18, y+h-30), "2–1", font=F(SANS_B, 16), fill=WHITE)

# ---------- leads ----------
leads = [
    dict(n=1, region="EUROPE · SPAIN", badge="VOTING", scene="spain",
         head="Spain votes: far right eyes power",
         dek="38.7M voters, 350 seats, 176 for a majority. Polls: PP 31.5%, PSOE 29%, Vox 17.9%.",
         why="WHY IT MATTERS: PP+Vox could put the far right in government for the first time since Franco.",
         src="Le Monde · Al Jazeera · El País"),
    dict(n=2, region="MIDEAST · HORMUZ", badge="CLAIM", scene="hormuz",
         head="Iran: 2 tankers hit mines",
         dek="IRGC says a supertanker exploded N of Khasab and a 2nd burned E of the strait. Ships unnamed, unverified.",
         why="WHY IT MATTERS: Hormuz carries a fifth of world oil — even claims spike risk and prices.",
         src="IRIB via Cumhuriyet · Tasnim"),
    dict(n=3, region="E. ASIA · TAIWAN", badge="CONFIRMED", scene="taiwan",
         head="Taiwan count final: KMT 11, DPP 10",
         dek="Final count Sun 00:20. Nuclear referendum YES 7,434,677 vs NO 4,557,768.",
         why="WHY IT MATTERS: DPP doubles local posts; voters order a nuclear U-turn for chip-era power.",
         src="CEC · Focus Taiwan · Taipei Times"),
]
LY, LH = 206, 240
lw = (W - 28 - 16) // 3
for i, L in enumerate(leads):
    x = 14 + i * (lw + 8)
    d.rounded_rectangle([x, LY, x+lw, LY+LH], radius=6, fill=WHITE, outline=RULE, width=1)
    {"spain": scene_spain, "hormuz": scene_hormuz, "taiwan": scene_taiwan}[L["scene"]](x+6, LY+6, lw-12, 84)
    disc(x+20, LY+20, 12, L["n"], DISC_COLORS[L["n"]-1])
    rf = F(SANS_B, 10)
    d.rectangle([x+36, LY+10, x+44+tw(L["region"], rf), LY+26], fill=WHITE)
    d.text((x+40, LY+12), L["region"], font=rf, fill=GREY)
    yy = para(x+10, LY+96, L["head"], F(SERIF_B, 19), lw-20, lh=22, maxlines=2)
    yy = para(x+10, yy+2, L["dek"], F(SANS, 11), lw-20, lh=14, maxlines=3)
    d.rectangle([x+10, yy+3, x+lw-10, yy+3+38], fill=(254, 243, 199))
    para(x+14, yy+6, L["why"], F(SANS, 10), lw-28, color=(120, 53, 15), lh=12, maxlines=3)
    bx = badge(x+10, LY+LH-22, L["badge"])
    d.text((bx, LY+LH-19), L["src"], font=F(SANS, 9), fill=GREY)

# ---------- mediums (10 = 5 x 2) ----------
mediums = [
    (4, "vote", "Victoria: Wilson wins big", "Coalition majority Sun; Labor just 3 seats.", "REPORTED", "ABC · Reuters"),
    (5, "talk", "Netanyahu–Eisenkot talks fail", "Sun Herzliya talks end: gaps too large.", "REPORTED", "CNN · Al Jazeera"),
    (6, "blast", "Kunar toll stands: 10 · 110", "Sat blast toll stands Sun; depot blamed.", "OFFICIAL", "AP · CNN"),
    (7, "strike", "Myanmar wedding: 21 dead", "Sat strike kills 21 incl. 5 children.", "REPORTED", "Reuters · AFP"),
    (8, "funeral", "Gaza: MSF mourns, clinic pauses", "MSF toll 17; clinic suspends Sun.", "REPORTED", "MSF · Reuters/AP"),
    (9, "missile", "Riyadh: 3 missiles intercepted", "Sun: 1 to Riyadh + 2 east downed.", "OFFICIAL", "SPA · QNA"),
    (10, "drone", "Kyiv night: 140 drones, 101 down", "101 neutralised; hits at 27 places.", "OFFICIAL", "Ukraine Air Force"),
    (11, "quake", "LA shakes on: 100+ aftershocks", "Strongest since 2014; no major damage.", "OFFICIAL", "USGS · CNN"),
    (12, "swiss", "Swiss say yes, no, yes, no", "Fireworks + arms YES; VAT, tax NO.", "CONFIRMED", "BFS · QNC"),
    (13, "tennis", "Davis Cup: Italy 2–1 Spain", "Doubles decider 6-2 7-5; 4th straight.", "CONFIRMED", "Reuters · ATP"),
]
MY, MH = 454, 124
mw = (W - 28 - 32) // 5
for i, (n, kind, head, dek, bdg, src) in enumerate(mediums):
    x = 14 + (i % 5) * (mw + 8); y = MY + (i // 5) * (MH + 8)
    d.rounded_rectangle([x, y, x+mw, y+MH], radius=6, fill=WHITE, outline=RULE, width=1)
    scene_generic(kind, x+5, y+5, mw-10, 44)
    disc(x+16, y+16, 10, n, DISC_COLORS[n-1])
    yy = para(x+8, y+53, head, F(SANS_B, 12), mw-16, lh=14, maxlines=2)
    yy = para(x+8, yy+1, dek, F(SANS, 9), mw-16, lh=11, maxlines=2)
    bx = badge(x+8, y+MH-20, bdg)
    d.text((bx, y+MH-17), src, font=F(SANS, 8), fill=GREY)

# ---------- bottom: map + briefs + date check ----------
BY = MY + 2 * (MH + 8) + 2
d.rounded_rectangle([14, BY, 330, H-14], radius=6, fill=(219, 234, 254), outline=RULE, width=1)
d.text((24, BY+8), "WHERE IT HAPPENED — pins 1–13", font=F(SANS_B, 11), fill=NAVY)
# crude coastline: green land blobs on blue sea
mx0, my0, mw2, mh2 = 24, BY+30, 296, 150
d.rectangle([mx0, my0, mx0+mw2, my0+mh2], fill=(125, 211, 252))
land = [(20, 30, 90, 70), (95, 18, 150, 55), (150, 30, 230, 80), (60, 75, 130, 120), (170, 85, 260, 130), (235, 15, 285, 45)]
for (a, b, c, e) in land:
    d.ellipse([mx0+a, my0+b, mx0+c, my0+e], fill=(134, 239, 172), outline=(22, 163, 74), width=1)
pins = {1: (52, 40), 2: (168, 62), 3: (262, 58), 4: (268, 122), 5: (150, 52), 6: (205, 48), 7: (240, 66),
        8: (144, 58), 9: (160, 74), 10: (128, 30), 11: (30, 62), 12: (66, 34), 13: (58, 46)}
for n, (px, py) in pins.items():
    disc(mx0+px, my0+py, 9, n, DISC_COLORS[n-1])
d.text((24, BY+186), "1 Spain · 2 Hormuz · 3 Taiwan · 4 Victoria · 5 Israel · 6 Kunar", font=F(SANS, 9), fill=INK)
d.text((24, BY+200), "7 Myanmar · 8 Gaza · 9 Riyadh · 10 Kyiv · 11 Los Angeles", font=F(SANS, 9), fill=INK)
d.text((24, BY+214), "12 Switzerland · 13 Bologna (Davis Cup)", font=F(SANS, 9), fill=INK)

# briefs
BX = 340
d.rounded_rectangle([BX, BY, 700, H-14], radius=6, fill=WHITE, outline=RULE, width=1)
d.text((BX+10, BY+8), "ALSO ON SUNDAY — 27 BRIEFS (sourced)", font=F(SANS_B, 11), fill=NAVY)
briefs = [
    "Exit poll PP 129–134, PSOE 119–124, Vox 44–48 — Sigma Dos",
    "Sirik: US drone hit boat, 2 hurt 1 missing — JFeed",
    "UKMTO: 2 tanker projectile hits Sat, Khasab — TML",
    "Army Navy claims 3rd tanker mined Sat — Mehr",
    "Yunlin by 173 votes; recount sought — CEC",
    "Taipei: Chiang re-elected 53.7% — NewsWLD",
    "Kamchatka M6.7, ~191 km deep, no tsunami — USGS",
    "Moscow claims 1,246 drones down Sat (CLAIM) — MoD",
    "Moscow claims 1,017 more Sun night (CLAIM)",
    "Ukraine: 10 killed Sat; Nizhyn 7 dead — QNC",
    "Zaporizhzhia: 700+ drones/day, 1 killed — Fedorov",
    "Mrauk-U: 28 bodies counted Sun — Asia Daily",
    "Magway school Thu killed 29 — NUG (Thu)",
    "Gaza medics: 5 killed Fri — ABC (Fri)",
    "Jazan refinery strike kills 1 — Modern",
    "Houthis claim 5 ops in 48h (CLAIM) — Saree",
    "LA quake felt by 15.8M — USGS/NYPost",
    "Premier Carroll loses own seat — ABC",
    "Floods: 34 dead Ecuador, Piura hit — Al Jazeera",
    "Cygnus XL to ISS Sun, ~11,000 lb — NASA",
    "Qatar pole: Russell 1:21.695 — F1.com",
    "Qatar race: Antonelli wins Sun — F1 History",
    "Tbilisi rally for EU path — AFP/RFE",
    "Tirana clashes: 30 injured — AP",
    "Black Friday $13.1bn +11% (Fri) — Adobe",
    "CIS outlier: PSOE 34.4% > PP 24.7% — CIS",
    "Markets shut Sun; Cyber Mon $15.1bn — Adobe",
]
fb = F(SANS, 9)
yy = BY + 28
for i, b in enumerate(briefs):
    d.text((BX+10, yy), f"{i+14}.", font=F(SANS_B, 9), fill=RED)
    yy = para(BX+32, yy, b, fb, 700-BX-42, lh=10, maxlines=1)

# date check + how sure
DX = 708
d.rounded_rectangle([DX, BY, W-14, H-14], radius=6, fill=(254, 242, 242), outline=(252, 165, 165), width=1)
d.text((DX+10, BY+8), "DATE CHECK — NOT SUNDAY NEWS", font=F(SANS_B, 11), fill=(153, 27, 27))
checks = [
    "Thu 26: Hormuz drone strike",
    "Thu 26: Piura rain begins",
    "Fri 27: MSF clinic strike",
    "Fri 27: Black Friday sales",
    "Fri 27: Magway school strike",
    "Sat 28: Taiwan vote",
    "Sat 28: Victoria vote",
    "Sat 28: Kunar blast",
    "Sat 28: Myanmar strike",
    "Sat 28: LA M5.0 mainshock",
    "Sat 28: Tbilisi + Tirana",
    "Sat 28: Kyiv 162/141 night",
]
yy = BY + 28
for c in checks:
    d.text((DX+10, yy), "✕ " + c, font=F(SANS, 10), fill=(127, 29, 29)); yy += 12
yy += 2
d.text((DX+10, yy), "HOW SURE?", font=F(SANS_B, 11), fill=NAVY); yy += 16
for lab, desc in [("CONFIRMED", "counted / final"), ("OFFICIAL", "authority figures"),
                  ("REPORTED", "named sources"), ("CLAIM", "one side, unverified"), ("VOTING", "happening today")]:
    bx = badge(DX+10, yy, lab)
    d.text((bx, yy+2), desc, font=F(SANS, 10), fill=INK); yy += 18

img.save(OUT, optimize=True)
print("saved", OUT, os.path.getsize(OUT), img.size)
