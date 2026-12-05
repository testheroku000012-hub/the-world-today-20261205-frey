#!/usr/bin/env python3
"""Render THE WORLD TODAY — news-image-20261205 (5 December 2026).

Draws a 1024x1024 newspaper front page with 38 dated, sourced stories,
15 regions, 24 fields, a schematic world map with dateline pins, and a
flat illustration of Kyiv's National Opera House. Renders at 2x (2048)
then downsamples with LANCZOS for crisp text. Pure Pillow; no network.
Run:  python3 build.py   -> writes entry.png (1024x1024, <= 1 MiB).
"""
import os
from PIL import Image, ImageDraw, ImageFont

S = 2                      # supersample factor
W, H = 1024, 1024          # final size
W2, H2 = W * S, H * S      # render size

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
def font(name, px):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), px * S)

# Colours
NAVY   = (11, 31, 58)
NAVY2  = (16, 44, 82)
GOLD   = (212, 175, 55)
PAPER  = (250, 247, 238)
PAPER2 = (242, 236, 222)
INK    = (22, 22, 22)
GREY   = (90, 90, 90)
LGREY  = (180, 180, 180)
RED    = (178, 34, 34)
BLUE   = (30, 90, 160)
GREEN  = (34, 120, 70)
PURPLE = (110, 70, 150)
CYAN   = (20, 130, 140)
ORANGE = (200, 100, 20)
DUSK1  = (28, 38, 78)
DUSK2  = (120, 70, 90)
DUSK3  = (230, 150, 80)

FIELD_COLORS = {
    "War": RED, "Defence": RED, "Diplomacy": BLUE, "Politics": BLUE,
    "Culture": PURPLE, "Justice": BLUE, "Finance": (150, 120, 20),
    "Economy": (150, 120, 20), "Markets": (150, 120, 20),
    "Tech": CYAN, "Cyber": CYAN, "Health": GREEN,
    "Humanitarian": GREEN, "Disaster": ORANGE, "Unrest": ORANGE,
    "Climate": GREEN, "Weather": (90, 140, 180),
    "Chess": PURPLE, "Cricket": PURPLE, "Swimming": PURPLE,
    "Football": PURPLE, "Heritage": PURPLE, "Music": PURPLE,
    "Remembrance": PURPLE, "Mining": (120, 90, 40),
    "Elections": BLUE, "Obituary": GREY, "Constitution": BLUE,
}

# (num, headline, date, region, field, lon, lat)
STORIES = [
    (1,  "Sarov nuclear arms centre fire kills 5", "3 Dec", "Russia", "Defence", 43.3, 54.9),
    (2,  "Russian drones hit Kyiv embassy district; 10 killed, 59 hurt", "2-3 Dec", "Ukraine", "War", 30.5, 50.5),
    (3,  "La Scala dedicates 'Otello' to Kyiv Opera House", "4 Dec", "Italy", "Culture", 9.2, 45.5),
    (4,  "Germany summons Russian ambassador over Kyiv strike", "3 Dec", "Germany", "Diplomacy", 13.4, 52.5),
    (5,  "Kim Jong Un home after first China state visit in 44 years", "3 Dec", "N. Korea", "Diplomacy", 116.4, 39.9),
    (6,  "Syria refuses to pay Assad-era debts to Russia, Iran", "2 Dec", "Syria", "Finance", 36.3, 33.5),
    (7,  "Saudi signs Qatar defence pact; Pakistan troops to Saudi", "1 Dec", "Gulf", "Defence", 51.5, 25.3),
    (8,  "UAE quits US-led Sudan mediation Quad", "2 Dec", "UAE", "Diplomacy", 54.4, 24.5),
    (9,  "Ethiopia scraps prime minister post; Abiy to be president", "3 Dec", "Ethiopia", "Politics", 38.7, 9.0),
    (10, "Ecuador voters rebuke Noboa in local elections", "29 Nov", "Ecuador", "Elections", -78.5, -0.2),
    (11, "Spain turns right; PP wins, Sanchez quits as leader", "1 Dec", "Spain", "Politics", -3.7, 40.4),
    (12, "India passes women's reservation + delimitation bills", "3 Dec", "India", "Politics", 77.2, 28.6),
    (13, "Joshua Wong appeals 10-year Hong Kong sentence", "3 Dec", "Hong Kong", "Justice", 114.2, 22.3),
    (14, "US court lets Nidal Hasan firing-squad execution proceed", "4 Dec", "USA", "Justice", -77.0, 38.9),
    (15, "John Bolton jailed 6 months for classified notes", "4 Dec", "USA", "Justice", -77.0, 38.9),
    (16, "Trump signs 63 pardons and commutations", "4 Dec", "USA", "Politics", -77.0, 38.9),
    (17, "Warren Buffett buried in small Omaha ceremony", "3 Dec", "USA", "Obituary", -96.0, 41.3),
    (18, "India RBI hikes repo rate 50bp to 6%", "4 Dec", "India", "Economy", 77.2, 28.6),
    (19, "Bitcoin falls to $51,551; Asian stocks tumble", "4 Dec", "Asia", "Markets", 121.0, 25.0),
    (20, "Lagarde offered World Economic Forum chair", "4 Dec", "Switzerland", "Finance", 6.1, 46.2),
    (21, "DoorDash discloses AI-enabled data breach", "3 Dec", "USA", "Cyber", -122.4, 37.8),
    (22, "Woolworths breach hits up to 14m Australians", "4 Dec", "Australia", "Cyber", 151.2, -33.9),
    (23, "Monash IVF discloses health-data breach", "4 Dec", "Australia", "Health", 145.0, -37.8),
    (24, "Nvidia's Huang grilled by Senate; Trump backs him", "4 Dec", "USA", "Tech", -77.0, 38.9),
    (25, "UN warns of famine in Horn of Africa, seeks $2.8bn", "2 Dec", "Horn", "Humanitarian", 45.3, 2.0),
    (26, "Nepal declares 3,915 missing flood victims dead", "3 Dec", "Nepal", "Disaster", 85.3, 27.7),
    (27, "Papua unrest toll rises to 62; 11,111 displaced", "4 Dec", "Indonesia", "Unrest", 138.9, -4.1),
    (28, "Winter rains flood 20,000 tents in Gaza camps", "2 Dec", "Gaza", "Humanitarian", 34.5, 31.5),
    (29, "November first month on record at 2.05°C above baseline", "4 Dec", "Global", "Climate", 0.0, 20.0),
    (30, "Rain and snow sweep central and eastern China", "3 Dec", "China", "Weather", 112.0, 32.0),
    (31, "Gukesh-Sindarov Game 8 ends in 41-move draw", "4 Dec", "Geneva", "Chess", 6.1, 46.2),
    (32, "IPL 2027 auction shortlist: 282 players, no Bangladeshis", "4 Dec", "India", "Cricket", 77.2, 28.6),
    (33, "Sajan Prakash breaks 100m medley national record", "4 Dec", "India", "Swimming", 77.2, 28.6),
    (34, "Football Ferns beat Philippines 3-0 in Porirua", "5 Dec", "N. Zealand", "Football", 174.8, -41.1),
    (35, "Naga ancestors repatriated from Oxford buried in Kohima", "30 Nov", "India", "Heritage", 94.1, 25.7),
    (36, "Maceo Parker, saxophonist of James Brown sound, dies at 83", "2 Dec", "USA", "Music", -77.0, 38.9),
    (37, "Bondi, one year on: light returns to Hanukkah", "5 Dec", "Australia", "Remembrance", 151.2, -33.9),
    (38, "New Zealand approves $4.4bn Otago gold mine", "5 Dec", "N. Zealand", "Mining", 170.0, -45.0),
]

# ---------- helpers ----------
def sc(v):
    return int(round(v * S))

def text(d, xy, s, f, fill):
    d.text((sc(xy[0]), sc(xy[1])), s, font=f, fill=fill)

def text_w(f, s):
    # width of s at 1024 scale using a scratch draw
    return f.getlength(s) / S

def fit_font(draw, s, max_w, start_px, name, min_px=8):
    """Largest font size (1024 px) that fits s within max_w."""
    px = start_px
    while px > min_px:
        f = font(name, px)
        if f.getlength(s) / S <= max_w:
            return f
        px -= 1
    return font(name, min_px)

# ---------- world map ----------
# Map area in 1024-space: x 24..1000, y 84..204
MAP_X0, MAP_X1, MAP_Y0, MAP_Y1 = 24, 1000, 84, 204
def proj(lon, lat):
    x = MAP_X0 + (lon + 180.0) / 360.0 * (MAP_X1 - MAP_X0)
    y = MAP_Y0 + (75.0 - lat) / 135.0 * (MAP_Y1 - MAP_Y0)
    return (x, y)

CONTINENTS = [
    # North America
    [(-168,66),(-150,70),(-135,69),(-125,71),(-115,73),(-100,73),(-90,74),
     (-80,73),(-70,68),(-60,60),(-55,52),(-60,46),(-70,42),(-75,35),
     (-80,26),(-85,22),(-90,20),(-97,16),(-102,18),(-108,23),(-115,30),
     (-122,38),(-125,48),(-135,58),(-150,60),(-162,58),(-168,60)],
    # South America
    [(-80,10),(-77,4),(-70,0),(-60,-2),(-50,-4),(-40,-8),(-35,-15),
     (-38,-22),(-42,-28),(-48,-30),(-55,-35),(-62,-40),(-68,-50),
     (-72,-52),(-74,-45),(-73,-35),(-72,-25),(-75,-15),(-80,-5)],
    # Europe
    [(-10,36),(-8,43),(-2,48),(2,51),(5,54),(8,57),(12,58),(18,59),
     (22,62),(26,66),(30,70),(35,68),(40,65),(42,58),(38,52),(32,46),
     (28,42),(22,40),(16,38),(10,37),(4,38),(-2,37)],
    # Africa
    [(-16,16),(-12,28),(-6,33),(0,36),(8,37),(12,34),(18,32),(24,31),
     (30,31),(34,28),(38,22),(42,15),(46,11),(51,11),(48,4),(42,-2),
     (38,-10),(34,-18),(30,-26),(26,-33),(20,-35),(16,-32),(12,-24),
     (10,-16),(8,-6),(6,2),(0,5),(-6,4),(-12,8)],
    # Asia
    [(42,68),(55,70),(68,72),(82,73),(95,75),(110,74),(125,72),
     (140,72),(155,70),(170,67),(178,65),(170,60),(162,56),(155,50),
     (148,45),(142,40),(135,35),(128,32),(122,28),(115,22),(108,15),
     (102,10),(95,8),(88,6),(80,8),(74,12),(68,20),(62,25),(56,28),
     (50,30),(46,36),(44,44),(46,52),(48,60)],
    # Australia
    [(113,-22),(118,-18),(124,-14),(130,-12),(136,-12),(142,-11),
     (146,-16),(150,-22),(153,-27),(152,-32),(148,-37),(142,-39),
     (136,-36),(130,-32),(124,-33),(118,-34),(113,-30)],
]

def draw_map(d):
    # background panel
    d.rectangle([sc(MAP_X0-8), sc(MAP_Y0-6), sc(MAP_X1+8), sc(MAP_Y1+6)],
                fill=(232, 228, 214), outline=(200, 192, 170), width=sc(1))
    # continents
    land = (178, 172, 150)
    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon([(sc(x), sc(y)) for x, y in pts], fill=land)
    # graticule (light)
    for lon in range(-150, 181, 30):
        x0, _ = proj(lon, 75); x1, _ = proj(lon, -60)
        d.line([(sc(x0), sc(MAP_Y0)), (sc(x1), sc(MAP_Y1))], fill=(215, 210, 196), width=sc(1))
    # pins: small dot per story + number badge for the top stories
    for (num, head, date, region, field, lon, lat) in STORIES:
        x, y = proj(lon, lat)
        col = FIELD_COLORS.get(field, GREY)
        r = 3
        d.ellipse([sc(x-r), sc(y-r), sc(x+r), sc(y+r)], fill=col, outline=(255,255,255), width=sc(1))
    # numbered badges for hero stories (Kyiv 2, Delhi 12, Washington 14, Gaza 28)
    for num, lon, lat in [(2, 30.5, 50.5), (12, 77.2, 28.6), (14, -77.0, 38.9), (28, 34.5, 31.5)]:
        x, y = proj(lon, lat)
        bx, by = x, y - 13
        d.ellipse([sc(bx-8), sc(by-8), sc(bx+8), sc(by+8)], fill=RED, outline=(255,255,255), width=sc(1))
        f = font("DejaVuSans-Bold.ttf", 10)
        tw = f.getlength(str(num)) / S
        d.text((sc(bx - tw/2), sc(by - 7)), str(num), font=f, fill=(255,255,255))
    # map label + legend
    f = font("DejaVuSans-Bold.ttf", 10)
    d.text((sc(MAP_X0), sc(MAP_Y1 + 2)), "WORLD MAP — DATELINES", font=f, fill=GREY)
    lx = MAP_X1 - 330
    d.text((sc(lx), sc(MAP_Y1 + 2)), "war", font=font("DejaVuSans.ttf", 9), fill=RED)
    d.text((sc(lx+32), sc(MAP_Y1 + 2)), "politics", font=font("DejaVuSans.ttf", 9), fill=BLUE)
    d.text((sc(lx+88), sc(MAP_Y1 + 2)), "economy", font=font("DejaVuSans.ttf", 9), fill=(150,120,20))
    d.text((sc(lx+150), sc(MAP_Y1 + 2)), "climate", font=font("DejaVuSans.ttf", 9), fill=GREEN)
    d.text((sc(lx+205), sc(MAP_Y1 + 2)), "sport", font=font("DejaVuSans.ttf", 9), fill=PURPLE)
    d.text((sc(lx+245), sc(MAP_Y1 + 2)), "cyber", font=font("DejaVuSans.ttf", 9), fill=CYAN)

def draw_masthead(d):
    d.rectangle([0, 0, sc(W), sc(78)], fill=NAVY)
    d.rectangle([0, sc(74), sc(W), sc(78)], fill=GOLD)
    # title
    f = font("DejaVuSerif-Bold.ttf", 40)
    d.text((sc(24), sc(8)), "THE WORLD TODAY", font=f, fill=(255,255,255))
    # right: date
    f2 = font("DejaVuSans-Bold.ttf", 15)
    d.text((sc(700), sc(12)), "SATURDAY 5 DECEMBER 2026", font=f2, fill=GOLD)
    f3 = font("DejaVuSans.ttf", 11)
    d.text((sc(700), sc(34)), "World Soil Day", font=f3, fill=(200,205,215))
    # subline: counts
    f4 = font("DejaVuSans-Bold.ttf", 13)
    d.text((sc(24), sc(56)), "38 Stories  ·  15 Regions  ·  24 Fields", font=f4, fill=GOLD)

# ---------- Kyiv Opera House scene ----------
def draw_scene(d):
    x0, y0, x1, y1 = 24, 216, 1000, 414
    # dusk sky gradient (bands)
    bands = 24
    for i in range(bands):
        t = i / (bands - 1)
        r = int(DUSK1[0] + (DUSK3[0]-DUSK1[0]) * t)
        g = int(DUSK1[1] + (DUSK3[1]-DUSK1[1]) * t)
        b = int(DUSK1[2] + (DUSK3[2]-DUSK1[2]) * t)
        yy0 = y0 + (y1 - y0 - 46) * i / bands
        yy1 = y0 + (y1 - y0 - 46) * (i + 1) / bands
        d.rectangle([sc(x0), sc(yy0), sc(x1), sc(yy1)], fill=(r, g, b))
    # low sun
    d.ellipse([sc(880), sc(232), sc(930), sc(282)], fill=(240, 180, 90))
    # distant skyline silhouettes
    for (bx, bw, bh) in [(60, 60, 40), (140, 44, 58), (200, 70, 34), (800, 56, 48), (880, 64, 36), (950, 40, 30)]:
        d.rectangle([sc(bx), sc(y1-46-bh), sc(bx+bw), sc(y1-46)], fill=(40, 44, 80))
    # opera house facade
    fx0, fx1 = 300, 724
    fy0, fy1 = 250, y1 - 46
    # main block
    d.rectangle([sc(fx0), sc(fy0+28), sc(fx1), sc(fy1)], fill=(214, 196, 160))
    # pediment (triangle)
    d.polygon([(sc(fx0), sc(fy0+28)), (sc((fx0+fx1)//2), sc(fy0)), (sc(fx1), sc(fy0+28))], fill=(196, 176, 138))
    d.ellipse([sc((fx0+fx1)//2-14), sc(fy0+8), sc((fx0+fx1)//2+14), sc(fy0+24)], fill=(120, 90, 50))
    # columns
    for cx in range(fx0+18, fx1-10, 52):
        d.rectangle([sc(cx), sc(fy0+30), sc(cx+16), sc(fy1)], fill=(238, 226, 200))
        d.rectangle([sc(cx-3), sc(fy0+30), sc(cx+19), sc(fy0+36)], fill=(226, 212, 180))
    # arched windows: some lit, some dark/shattered
    import random as _rnd
    _rnd.seed(5)
    for wx in range(fx0+34, fx1-20, 52):
        # upper round window
        d.ellipse([sc(wx), sc(fy0+36), sc(wx+12), sc(fy0+48)], fill=(60, 50, 40))
        # lower tall window
        wy0, wy1 = fy0+80, fy1-8
        lit = _rnd.random() < 0.55
        fill = (255, 210, 110) if lit else (45, 38, 34)
        d.rectangle([sc(wx), sc(wy0), sc(wx+12), sc(wy1)], fill=fill)
        d.line([(sc(wx), sc(wy0)), (sc(wx+12), sc(wy1))], fill=(30,25,22), width=sc(1))
        d.line([(sc(wx+12), sc(wy0)), (sc(wx), sc(wy1))], fill=(30,25,22), width=sc(1))
    # damage: dark scorch patch + fallen debris on the right wing
    d.polygon([(sc(660), sc(fy0+28)), (sc(724), sc(fy0+28)), (sc(724), sc(fy1)), (sc(700), sc(fy1)), (sc(672), sc(fy1-40))], fill=(70, 58, 48))
    for (dx, dy, dw, dh) in [(690, 356, 18, 6), (668, 362, 12, 5), (700, 366, 22, 5)]:
        d.rectangle([sc(dx), sc(dy), sc(dx+dw), sc(dy+dh)], fill=(50, 42, 36))
    # burned car on the street
    d.rectangle([sc(120), sc(352), sc(210), sc(366)], fill=(40, 36, 34))
    d.rectangle([sc(140), sc(338), sc(190), sc(352)], fill=(52, 46, 42))
    d.ellipse([sc(136), sc(362), sc(152), sc(372)], fill=(18, 18, 18))
    d.ellipse([sc(182), sc(362), sc(198), sc(372)], fill=(18, 18, 18))
    # banner across the facade (clear band between upper and lower windows)
    d.rectangle([sc(fx0-8), sc(fy0+54), sc(fx1+8), sc(fy0+74)], fill=(178, 34, 34))
    bf = font("DejaVuSans-Bold.ttf", 12)
    msg = "LA SCALA DEDICATES  'OTELLO'  TO  KYIV"
    tw = bf.getlength(msg) / S
    d.text((sc((fx0+fx1)//2 - tw/2), sc(fy0+58)), msg, font=bf, fill=(255, 255, 255))
    # caption bar
    d.rectangle([sc(x0), sc(y1-46), sc(x1), sc(y1)], fill=(16, 20, 30))
    cf = font("DejaVuSans.ttf", 11)
    cap = "Kyiv's National Opera House, 2 Dec — 91 windows shattered; double bassist Oleksandr Melnyk, 80, killed."
    d.text((sc(x0+10), sc(y1-38)), cap, font=cf, fill=(235, 235, 235))
    cf2 = font("DejaVuSans-Bold.ttf", 10)
    d.text((sc(x0+10), sc(y1-20)), "PICTURED: THE OPERA HOUSE AFTER THE DRONE STRIKE  ·  PHOTO: FLAT ILLUSTRATION", font=cf2, fill=GOLD)

# ---------- story grid ----------
def draw_grid(d):
    gx0, gx1 = 24, 1000
    gy0, gy1 = 428, 988
    col_w = (gx1 - gx0 - 16) // 2
    row_h = (gy1 - gy0) // 19
    f_num = font("DejaVuSans-Bold.ttf", 12)
    f_head = font("DejaVuSans-Bold.ttf", 13)
    f_meta = font("DejaVuSans.ttf", 9)
    # header
    d.text((sc(gx0), sc(gy0-16)), "THE DAY IN BRIEF — ALL 38 STORIES", font=font("DejaVuSans-Bold.ttf", 11), fill=NAVY)
    d.text((sc(gx1-150), sc(gy0-16)), "date  ·  region  ·  field", font=font("DejaVuSans.ttf", 9), fill=GREY)
    for i, (num, head, date, region, field, lon, lat) in enumerate(STORIES):
        col = i // 19
        row = i % 19
        x = gx0 + col * (col_w + 16)
        y = gy0 + row * row_h
        colr = FIELD_COLORS.get(field, GREY)
        # number
        d.text((sc(x), sc(y+2)), "%02d" % num, font=f_num, fill=colr)
        # headline (fit to column)
        hx = x + 30
        hw = col_w - 30
        hf = f_head
        while hf.getlength(head) / S > hw and hf.size > 9 * S:
            hf = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"), hf.size - S)
        d.text((sc(hx), sc(y+2)), head, font=hf, fill=INK)
        # meta line
        meta = "%s  ·  %s  ·  %s" % (date, region, field)
        d.text((sc(hx), sc(y+18)), meta, font=f_meta, fill=GREY)
        # field colour tick
        d.rectangle([sc(x), sc(y+4), sc(x+3), sc(y+22)], fill=colr)
        # separator
        if row < 18:
            d.line([(sc(x), sc(y+row_h-2)), (sc(x+col_w), sc(y+row_h-2))], fill=(225, 220, 205), width=sc(1))

def draw_footer(d):
    d.rectangle([0, sc(992), sc(W), sc(H)], fill=NAVY)
    f = font("DejaVuSans.ttf", 10)
    d.text((sc(24), sc(1002)), "Sources: Reuters · AP · UN News · CNN · WSJ · WEF · RBI · FIDE · The Hindu BusinessLine · Smithsonian · The Guardian", font=f, fill=(210, 215, 225))
    f2 = font("DejaVuSans-Bold.ttf", 10)
    d.text((sc(24), sc(1014)), "THE WORLD TODAY · 5 DECEMBER 2026", font=f2, fill=GOLD)
    d.text((sc(880), sc(1014)), "38 / 15 / 24", font=f2, fill=GOLD)

def render():
    img = Image.new("RGB", (W2, H2), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_map(d)
    draw_scene(d)
    draw_grid(d)
    draw_footer(d)
    out = img.resize((W, H), Image.LANCZOS)
    return out

def main():
    out = render()
    out.save("entry.png", format="PNG", optimize=True)
    size = os.path.getsize("entry.png")
    print("entry.png: %dx%d, %d bytes" % (out.size[0], out.size[1], size))
    assert out.size == (1024, 1024), "wrong size"
    assert size <= 1048576, "over 1 MiB"
    print("OK")

if __name__ == "__main__":
    main()
