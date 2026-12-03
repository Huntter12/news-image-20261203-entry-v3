#!/usr/bin/env python3
"""news-image-20261203 v3 — front-page renderer.

Draws a 1024x1024 newspaper front page summing up Thursday 3 December
2026: 51 verified stories, 10 regions, 23 drawn scenes (3 leads + 20
briefs), plus a 28-item one-liner strip. All scenes are drawn in code
(no AI images, no network). Deterministic: same input -> same bytes.

Run:  python3 build.py   (writes entry.png next to this file)
"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 12
CW = W - 2 * MARGIN  # 1000

PAPER = (247, 241, 222)
NAVY = (14, 42, 92)
RED = (164, 31, 34)
GOLD = (217, 164, 65)
INK = (26, 26, 26)
MUTED = (90, 90, 90)
CARD = (255, 255, 255)
BORDER = (150, 140, 120)
GREEN = (21, 128, 61)
BLUE = (30, 90, 180)
OCEAN = (213, 232, 240)
LAND = (232, 205, 150)
LAND_EDGE = (190, 160, 110)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
F_SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
F_SANS = lambda s: font("DejaVuSans.ttf", s)
F_SERIF = lambda s: font("DejaVuSerif.ttf", s)


def text_w(f, s):
    return f.getlength(s)


def wrap(f, text, max_w):
    """Greedy word wrap; returns list of lines, each <= max_w wide."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if text_w(f, trial) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(f, text, max_w, max_lines, what):
    lines = wrap(f, text, max_w)
    assert len(lines) <= max_lines, (
        "%s wraps to %d lines (max %d): %r -> %r"
        % (what, len(lines), max_lines, text, lines))
    for ln in lines:
        assert text_w(f, ln) <= max_w, "%s line too wide: %r" % (what, ln)
    return lines


def draw_lines(d, lines, x, y, f, fill, leading):
    for ln in lines:
        d.text((x, y), ln, font=f, fill=fill)
        y += leading
    return y


# ---------------------------------------------------------------- data
# headline/deck text is the display copy; stories.md is the fact record.
# Each entry is one dict on one line: scene, number, tag, place, badge,
# headline, deck, (why for leads), source.
LEADS = [
    dict(scene="train", n=1, tag="SUMMIT", place="BEIJING", badge="CONFIRMED", headline="Kim rolls into Beijing by armoured train", deck="First state visit to China in 15 years. Kim meets Xi Jinping, who pledges stronger ties.", why="Pyongyang's closest ally, in person.", source="KCNA · Reuters"),
    dict(scene="ledger", n=2, tag="OBITUARY", place="OMAHA", badge="CONFIRMED", headline="Warren Buffett dies aged 96", deck="The legendary investor led Berkshire Hathaway for six decades. Tributes pour in worldwide.", why="The greatest investor of his age.", source="Berkshire Hathaway · Reuters"),
    dict(scene="quake", n=3, tag="QUAKE", place="ALEUTIAN ISLANDS", badge="CONFIRMED", headline="M7.5 quake shakes Alaska's Aleutians", deck="A magnitude 7.5 earthquake strikes near the Aleutian Islands. A tsunami warning is issued.", why="A Pacific warning, watched closely.", source="USGS · Reuters"),
]

BRIEFS = [
    dict(scene="un", n=4, tag="WAR CRIMES", place="LEBANON", badge="REPORTED", headline="UN finds war-crimes grounds", deck="UN cites reasonable grounds of war crimes in Lebanon.", source="UN · Reuters"),
    dict(scene="boat", n=5, tag="DISASTER", place="MAURITANIA", badge="CONFIRMED", headline="224 migrants dead in boat capsize", deck="At least 224 dead after a boat capsizes off Mauritania.", source="Reuters · AP"),
    dict(scene="kyiv", n=6, tag="WAR", place="KYIV", badge="REPORTED", headline="Strikes damage envoy's residence", deck="Russian strikes hit Kyiv and damage the envoy's residence.", source="Reuters · BBC"),
    dict(scene="reel", n=7, tag="OBITUARY", place="LONDON", badge="CONFIRMED", headline="Michael Caine, 93, dies", deck="The British screen legend dies aged 93.", source="BBC · Reuters"),
    dict(scene="capitol", n=8, tag="POLITICS", place="WASHINGTON", badge="CONFIRMED", headline="House forces out Epstein files", deck="The House votes 419–4 to force release of more files.", source="AP · Reuters"),
    dict(scene="satellite", n=9, tag="WAR", place="TEHRAN", badge="REPORTED", headline="Iran used Starlink in attacks", deck="Post reports Iran used Starlink in attacks on US forces.", source="Washington Post"),
    dict(scene="parliament", n=10, tag="POLITICS", place="NEW DELHI", badge="CONFIRMED", headline="Lok Sabha passes Delimitation Bill", deck="Passed by 363 votes: 850 seats, a 33% quota for women.", source="Reuters · The Hindu"),
    dict(scene="derrick", n=11, tag="ENERGY", place="HORMUZ", badge="REPORTED", headline="Brent tops $96 as Hormuz fears grow", deck="Brent climbs above $96 as Hormuz shipping fears grow.", source="Reuters"),
    dict(scene="storm", n=12, tag="WEATHER", place="CALIFORNIA", badge="REPORTED", headline="Storm threatens Southern California", deck="A powerful storm brings flash-flood fears to SoCal.", source="NWS · AP"),
    dict(scene="cricket", n=13, tag="CRICKET", place="INDIA", badge="CONFIRMED", headline="India–NZ Test drawn; series 0–0", deck="The Test ends in a draw; the series stands at 0–0.", source="Reuters · ESPNcricinfo"),
    dict(scene="clinic", n=14, tag="WAR", place="GAZA", badge="REPORTED", headline="Two MSF staff killed in Gaza strike", deck="A strike hits a Gaza clinic, killing two MSF workers.", source="MSF · Reuters"),
    dict(scene="church", n=15, tag="WAR", place="WEST BANK", badge="REPORTED", headline="Settlers torch West Bank churches", deck="Israeli settlers set fire to churches in the West Bank.", source="Reuters · AP"),
    dict(scene="elephant", n=16, tag="WILDLIFE", place="BOTSWANA", badge="CONFIRMED", headline="41 elephants die in Kalahari", deck="At least 41 die in the Kalahari; water shortage suspected.", source="BBC"),
    dict(scene="protest", n=17, tag="PROTEST", place="LA PAZ", badge="REPORTED", headline="Tear gas fired at La Paz drivers", deck="Police fire tear gas on day three of a transport strike.", source="AP"),
    dict(scene="paris", n=18, tag="ECONOMY", place="PARIS", badge="CONFIRMED", headline="French poverty highest since 1996", deck="Poverty in metropolitan France hits its highest since 1996.", source="Reuters · INSEE"),
    dict(scene="tokyo", n=19, tag="ECONOMY", place="TOKYO", badge="CONFIRMED", headline="Japan services hit six-month low", deck="Japan's services PMI eases to 50.9, a six-month low.", source="Reuters · S&P Global"),
    dict(scene="eustars", n=20, tag="ECONOMY", place="BRUSSELS", badge="CONFIRMED", headline="Eurozone jobless rate rises to 6.6%", deck="The eurozone jobless rate rises to 6.6% in October.", source="Eurostat · Reuters"),
    dict(scene="food", n=21, tag="AID", place="NEW YORK", badge="REPORTED", headline="US threatens UN food agency funds", deck="The US threatens to withhold funds from a UN food agency.", source="Reuters"),
    dict(scene="passport", n=22, tag="EUROPE", place="NICOSIA", badge="CONFIRMED", headline="Cyprus approved for Schengen", deck="The EU approves Greek Cyprus joining the Schengen area.", source="Reuters"),
    dict(scene="odi", n=23, tag="CRICKET", place="BANGLADESH", badge="CONFIRMED", headline="S. Africa win ODI by six wickets", deck="South Africa beat Bangladesh by six wickets in the 1st ODI.", source="ESPNcricinfo · Reuters"),
]

ONE_LINERS = [
    dict(place="BARCELONA", head="Blaze kills 4", src="AP"),
    dict(place="FALKLANDS", head="Tribunal rejects Argentina's bid to halt UK-led oil drilling", src="Reuters"),
    dict(place="BERLIN", head="Germany vows continued Ukraine support", src="Reuters"),
    dict(place="CLIMATE", head="November first month over 2°C above pre-industrial levels", src="Copernicus · BBC"),
    dict(place="LONDON", head="BBC launches independent review of Israel-Palestine coverage", src="BBC"),
    dict(place="VILNIUS", head="Lithuania stations troops at Kaliningrad border", src="Reuters"),
    dict(place="KYIV", head="Ukraine appeals for air defences; 60 Patriot interceptors await US approval", src="Reuters"),
    dict(place="CALIFORNIA", head="California sues Kalshi over illegal sports betting", src="Reuters"),
    dict(place="WASHINGTON", head="Trump urges Congress to approve a $1.5tn military budget", src="Reuters"),
    dict(place="BEIRUT", head="Rebuilding Lebanon to cost over $11bn, minister says", src="Reuters"),
    dict(place="FRANCE", head="Assad aide Bassam Hassan extradited from Lebanon over chemical-attack case", src="AFP"),
    dict(place="JERUSALEM", head="Jerusalem bread wins UNESCO heritage status for Palestine", src="UNESCO · AFP"),
    dict(place="KYIV", head="Jet drones kill 25 across Ukraine; German embassy and National Opera hit", src="BBC · Washington Post"),
    dict(place="KHARKIV", head="Bus-station strike kills 6 and wounds 12", src="AP"),
    dict(place="JERUSALEM", head="Eisenkot close to forming a new government, ousting Netanyahu", src="AP"),
    dict(place="CAPE TOWN", head="122 bodies found in funeral-parlour fraud probe", src="BBC"),
    dict(place="CONGO", head="Ebola vaccine trial begins", src="AP"),
    dict(place="KUWAIT", head="Army inquiry: drone that killed 6 US soldiers evaded defences", src="AP"),
    dict(place="WARSAW", head="Poland urges NATO to down Russian missiles before they land", src="AP"),
    dict(place="WASHINGTON", head="Senate passes Epstein bill, sending it to Trump", src="AP"),
    dict(place="WASHINGTON", head="Supreme Court splits on assault-weapons bans", src="AP"),
    dict(place="WASHINGTON", head="Nvidia's Huang grilled for 12 hours; lawmakers frustrated", src="AP"),
    dict(place="SCOTTSDALE", head="MLB locks out players in salary-cap fight", src="AP"),
    dict(place="ARABIAN SEA", head="EU force boards suspected Russian 'shadow fleet' tanker", src="BBC"),
    dict(place="ASUNCIÓN", head="Paraguay's ex-first lady charged over bank collapse", src="BBC"),
    dict(place="SANTIAGO", head="Chile frees French athletes over geoglyph photo", src="BBC"),
    dict(place="BANGKOK", head="Thai traditional dress joins UNESCO heritage list", src="UNESCO"),
    dict(place="TAMBOV", head="Kindergarten hit in Russian strike", src="Reuters"),
]

# regions as (count, name, chip colour); counts must sum to the story total.
REGIONS = [
    (2, "EAST ASIA", (31, 78, 121)),
    (11, "N. AMERICA", (15, 118, 110)),
    (3, "S. AMERICA", (109, 40, 217)),
    (10, "MIDDLE EAST", (164, 31, 34)),
    (16, "EUROPE", (37, 99, 235)),
    (2, "S. & C. ASIA", (146, 64, 14)),
    (4, "AFRICA", (21, 128, 61)),
    (1, "OCEANIA", (79, 70, 229)),
    (1, "SE ASIA", (0, 130, 130)),
    (1, "GLOBAL", (87, 83, 78)),
]

# numbers strip as (label, figure); each figure ties to a pictured story.
STATS = [
    ("WARREN BUFFETT'S AGE", "96"),
    ("MAGNITUDE, ALEUTIAN QUAKE", "7.5"),
    ("MIGRANTS DEAD OFF MAURITANIA", "224"),
    ("VOTES FOR DELIMITATION BILL", "363"),
    ("BRENT CRUDE, ABOVE", "$96+"),
    ("VOTES TO FORCE EPSTEIN FILES", "419"),
]

DATE_CHECK = [
    dict(lead="Not today's news: ", body="Estonia closed its Russia border (1 Dec); the M6.8 Mexico quake (30 Nov); the Myanmar school-bus crash (29 Nov); the Wallis Annenberg crossing opening (2 Dec); the US House energy bill (1 Dec); the French bank cyberattack (1 Dec)."),
    dict(lead="Correction: ", body="the Iran–Starlink report is the Washington Post's, citing US officials. The Epstein bill forces release; the files are not yet public."),
    dict(lead="Still to come: ", body="the tsunami all-clear; the Epstein files' timetable; the Beijing schedule."),
    dict(lead="Badges: ", body="CONFIRMED = official count or several outlets · REPORTED = a named outlet."),
]
# ---------------------------------------------------------------- scenes
# Every painter draws inside the box (x, y, w, h) and stays inside it.

def _sky(d, x, y, w, h, top, bot):
    for i in range(h):
        t = i / max(1, h - 1)
        c = tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3))
        d.line([(x, y + i), (x + w, y + i)], fill=c)


def scene_train(d, x, y, w, h):
    _sky(d, x, y, w, h, (18, 38, 78), (58, 88, 138))
    d.polygon([(x, y + h), (x + w * 0.16, y + h * 0.45),
               (x + w * 0.36, y + h * 0.45), (x + w * 0.28, y + h)],
              fill=(38, 58, 88))
    cy, ch = y + h * 0.36, h * 0.40
    for i in range(3):
        cx = x + w * 0.05 + i * w * 0.31
        cw = w * 0.28
        d.rectangle([cx, cy, cx + cw, cy + ch], fill=(26, 92, 40),
                    outline=(10, 48, 20))
        for j in range(3):
            wx = cx + cw * 0.14 + j * cw * 0.29
            d.rectangle([wx, cy + ch * 0.22, wx + cw * 0.16, cy + ch * 0.52],
                        fill=(255, 214, 90))
        d.rectangle([cx, cy + ch * 0.78, cx + cw, cy + ch], fill=(10, 48, 20))
    fx = x + w * 0.92
    d.line([(fx, y + h * 0.08), (fx, y + h * 0.36)], fill=(225, 225, 225), width=2)
    d.polygon([(fx, y + h * 0.08), (fx + w * 0.08, y + h * 0.15),
               (fx, y + h * 0.22)], fill=(200, 30, 30))
    d.rectangle([x, y + h - 4, x + w, y + h], fill=(28, 28, 28))


def scene_ledger(d, x, y, w, h):
    _sky(d, x, y, w, h, (250, 244, 220), (238, 222, 188))
    base = y + h - 7
    bars = [0.30, 0.55, 0.42, 0.72, 0.60, 0.95]
    bw = w / (len(bars) * 1.6)
    for i, v in enumerate(bars):
        bx = x + 6 + i * (w - 12) / len(bars)
        bh = v * (h - 16)
        col = (26, 92, 40) if i % 2 == 0 else GOLD
        d.rectangle([bx, base - bh, bx + bw, base], fill=col)
    pts = [(x + 6 + i * (w - 12) / len(bars) + bw / 2,
            base - v * (h - 16) - 4) for i, v in enumerate(bars)]
    d.line(pts, fill=RED, width=2)
    cx, cy, r = x + w - 15, y + 13, 10
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD,
              outline=(120, 85, 20))
    d.text((cx - 4, cy - 8), "$", font=F_SANS_B(13), fill=(90, 60, 10))


def scene_quake(d, x, y, w, h):
    _sky(d, x, y, w, h, (28, 48, 88), (118, 148, 188))
    d.polygon([(x, y + h * 0.75), (x + w * 0.30, y + h * 0.25),
               (x + w * 0.55, y + h * 0.75)], fill=(68, 73, 83))
    d.polygon([(x + w * 0.45, y + h * 0.75), (x + w * 0.70, y + h * 0.35),
               (x + w * 0.95, y + h * 0.75)], fill=(88, 93, 103))
    d.polygon([(x + w * 0.26, y + h * 0.33), (x + w * 0.30, y + h * 0.25),
               (x + w * 0.34, y + h * 0.33), (x + w * 0.30, y + h * 0.42)],
              fill=(245, 245, 245))
    d.line([(x + w * 0.52, y + h * 0.55), (x + w * 0.55, y + h * 0.65),
            (x + w * 0.51, y + h * 0.75)], fill=(255, 220, 60), width=2)
    d.line([(x + w * 0.68, y + h * 0.30), (x + w * 0.72, y + h * 0.38),
            (x + w * 0.70, y + h * 0.46)], fill=(255, 220, 60), width=2)
    for i in range(3):
        yy = y + h * (0.78 + i * 0.07)
        d.arc([x + 4, yy - 3, x + w - 4, yy + 5], 0, 180, fill=(255, 255, 255))


def scene_un(d, x, y, w, h):
    _sky(d, x, y, w, h, (198, 218, 234), (234, 240, 245))
    bw, bh = w * 0.44, h * 0.60
    bx, by = x + w * 0.08, y + h - bh - 4
    d.rectangle([bx, by, bx + bw, by + bh], fill=(40, 90, 160))
    for i in range(5):
        for j in range(6):
            d.rectangle([bx + 5 + j * (bw - 10) / 6, by + 5 + i * (bh - 10) / 5,
                         bx + 5 + (j + 0.6) * (bw - 10) / 6,
                         by + 5 + (i + 0.6) * (bh - 10) / 5],
                        fill=(190, 215, 240))
    fx = x + w * 0.66
    d.line([(fx, y + 6), (fx, y + h - 6)], fill=(60, 60, 60), width=2)
    d.rectangle([fx, y + 6, fx + w * 0.24, y + 18], fill=(30, 90, 180))
    d.ellipse([fx + 4, y + 9, fx + 12, y + 17], outline=(255, 255, 255))
    d.rectangle([x + w * 0.62, y + h - 12, x + w * 0.96, y + h - 6],
                fill=(120, 80, 40))


def scene_boat(d, x, y, w, h):
    _sky(d, x, y, w, h, (14, 34, 68), (48, 78, 128))
    d.ellipse([x + w - 22, y + 5, x + w - 8, y + 19], fill=(240, 230, 190))
    d.polygon([(x + w * 0.20, y + h * 0.55), (x + w * 0.80, y + h * 0.55),
               (x + w * 0.72, y + h * 0.38), (x + w * 0.30, y + h * 0.38)],
              fill=(150, 60, 40))
    d.polygon([(x + w * 0.30, y + h * 0.38), (x + w * 0.72, y + h * 0.38),
               (x + w * 0.66, y + h * 0.30), (x + w * 0.36, y + h * 0.30)],
              fill=(110, 40, 30))
    for i in range(4):
        yy = y + h * (0.62 + i * 0.09)
        d.arc([x + 2, yy - 4, x + w - 2, yy + 6], 0, 180, fill=(255, 255, 255))
    d.ellipse([x + w * 0.12, y + h * 0.60, x + w * 0.17, y + h * 0.66],
              fill=(255, 200, 120))


def scene_kyiv(d, x, y, w, h):
    _sky(d, x, y, w, h, (10, 16, 44), (30, 40, 80))
    for sx, sy in [(0.15, 0.15), (0.45, 0.10), (0.75, 0.20), (0.90, 0.08)]:
        d.ellipse([x + w * sx - 1, y + h * sy - 1, x + w * sx + 1, y + h * sy + 1],
                  fill=(255, 255, 220))
    d.ellipse([x + w - 24, y + 5, x + w - 10, y + 19], fill=(240, 235, 200))
    base = y + h - 4
    for i, (bw, bh) in enumerate([(0.10, 0.45), (0.08, 0.60), (0.12, 0.38),
                                  (0.09, 0.55), (0.11, 0.42)]):
        bx = x + w * (0.04 + i * 0.19)
        d.rectangle([bx, base - h * bh, bx + w * bw, base], fill=(12, 14, 30))
        for wy in range(2):
            wy0 = base - h * bh + 3 + wy * 8
            if wy0 + 4 <= base - 1:
                d.rectangle([bx + 3, wy0, bx + w * bw - 3, wy0 + 4],
                            fill=(255, 210, 90))
    d.line([(x + w * 0.55, y + h * 0.10), (x + w * 0.75, y + h * 0.42)],
           fill=(255, 120, 60), width=2)
    d.ellipse([x + w * 0.73, y + h * 0.40, x + w * 0.77, y + h * 0.44],
              fill=(255, 180, 80))


def scene_reel(d, x, y, w, h):
    _sky(d, x, y, w, h, (245, 240, 225), (224, 214, 194))
    cx, cy, r = x + w * 0.30, y + h * 0.52, min(w, h) * 0.34
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(40, 40, 44),
              outline=(200, 180, 120), width=2)
    for ang in range(0, 360, 60):
        px = cx + r * 0.62 * math.cos(math.radians(ang))
        py = cy + r * 0.62 * math.sin(math.radians(ang))
        d.ellipse([px - r * 0.22, py - r * 0.22, px + r * 0.22, py + r * 0.22],
                  fill=(245, 240, 225))
    d.ellipse([cx - r * 0.16, cy - r * 0.16, cx + r * 0.16, cy + r * 0.16],
              fill=(200, 180, 120))
    fx = x + w * 0.62
    d.rectangle([fx, y + 4, x + w - 4, y + h - 4], fill=(30, 30, 34))
    seg = (h - 8) / 3
    for i in range(3):
        yy = y + 4 + i * seg
        d.rectangle([fx + 4, yy + 1, x + w - 8, yy + seg - 1],
                    fill=(220, 200, 140))


def scene_capitol(d, x, y, w, h):
    _sky(d, x, y, w, h, (188, 208, 228), (240, 242, 245))
    cx = x + w / 2
    base = y + h - 4
    d.rectangle([x + w * 0.14, base - h * 0.30, x + w * 0.86, base],
                fill=(235, 232, 225), outline=(150, 140, 120))
    for i in range(6):
        px = x + w * (0.18 + i * 0.13)
        d.rectangle([px, base - h * 0.30, px + 4, base - h * 0.08],
                    fill=(200, 195, 185))
    d.pieslice([cx - w * 0.20, base - h * 0.78, cx + w * 0.20, base - h * 0.22],
               180, 360, fill=(245, 242, 235), outline=(150, 140, 120))
    d.rectangle([cx - 2, base - h * 0.92, cx + 2, base - h * 0.76],
                fill=(120, 110, 95))
    d.ellipse([cx - 3, base - h * 0.98, cx + 3, base - h * 0.90],
              fill=RED)


def scene_satellite(d, x, y, w, h):
    _sky(d, x, y, w, h, (8, 12, 34), (24, 34, 70))
    for sx, sy in [(0.10, 0.20), (0.30, 0.10), (0.60, 0.18), (0.85, 0.10),
                   (0.95, 0.35), (0.20, 0.45)]:
        d.ellipse([x + w * sx - 1, y + h * sy - 1, x + w * sx + 1, y + h * sy + 1],
                  fill=(255, 255, 220))
    cx, cy = x + w * 0.50, y + h * 0.50
    d.rectangle([cx - w * 0.10, cy - h * 0.18, cx + w * 0.10, cy + h * 0.18],
                fill=(200, 200, 210), outline=(120, 120, 130))
    d.rectangle([cx - w * 0.32, cy - h * 0.10, cx - w * 0.12, cy + h * 0.10],
                fill=(30, 90, 180))
    d.rectangle([cx + w * 0.12, cy - h * 0.10, cx + w * 0.32, cy + h * 0.10],
                fill=(30, 90, 180))
    for i in range(3):
        d.line([(cx - w * 0.32 + i * 4, cy - h * 0.10),
                (cx - w * 0.32 + i * 4, cy + h * 0.10)], fill=(120, 170, 230))
    d.line([(cx, cy - h * 0.18), (cx + w * 0.18, cy - h * 0.42)],
           fill=(220, 220, 220), width=2)
    d.ellipse([cx + w * 0.16, cy - h * 0.48, cx + w * 0.20, cy - h * 0.40],
              fill=(255, 220, 60))


def scene_parliament(d, x, y, w, h):
    _sky(d, x, y, w, h, (240, 230, 210), (220, 205, 175))
    base = y + h - 4
    d.rectangle([x + w * 0.10, base - h * 0.35, x + w * 0.90, base],
                fill=(200, 60, 50), outline=(120, 30, 25))
    for i in range(7):
        px = x + w * (0.14 + i * 0.11)
        d.rectangle([px, base - h * 0.35, px + 4, base - h * 0.10],
                    fill=(245, 235, 220))
    d.polygon([(x + w * 0.30, base - h * 0.35), (x + w * 0.50, base - h * 0.75),
               (x + w * 0.70, base - h * 0.35)], fill=(200, 60, 50),
              outline=(120, 30, 25))
    d.ellipse([x + w * 0.47, base - h * 0.62, x + w * 0.53, base - h * 0.52],
              fill=GOLD)
    d.rectangle([x + w * 0.46, base - h * 0.95, x + w * 0.54, base - h * 0.72],
                fill=(120, 30, 25))


def scene_derrick(d, x, y, w, h):
    _sky(d, x, y, w, h, (250, 220, 160), (240, 190, 120))
    d.ellipse([x + w - 24, y + 4, x + w - 8, y + 20], fill=(255, 240, 180))
    base = y + h - 4
    d.polygon([(x + w * 0.30, base), (x + w * 0.44, y + h * 0.15),
               (x + w * 0.56, y + h * 0.15), (x + w * 0.70, base)],
              fill=(60, 60, 66), outline=(30, 30, 34))
    d.line([(x + w * 0.44, y + h * 0.15), (x + w * 0.56, y + h * 0.15)],
           fill=(30, 30, 34), width=2)
    d.line([(x + w * 0.50, y + h * 0.15), (x + w * 0.50, y + h * 0.30)],
           fill=(30, 30, 34), width=2)
    d.rectangle([x + w * 0.06, base - h * 0.12, x + w * 0.28, base],
                fill=(40, 40, 44))
    d.ellipse([x + w * 0.12, base - h * 0.30, x + w * 0.22, base - h * 0.12],
              fill=(20, 20, 24))


def scene_storm(d, x, y, w, h):
    _sky(d, x, y, w, h, (70, 80, 100), (150, 160, 175))
    d.ellipse([x + w * 0.10, y + h * 0.12, x + w * 0.42, y + h * 0.45],
              fill=(90, 95, 110))
    d.ellipse([x + w * 0.30, y + h * 0.05, x + w * 0.62, y + h * 0.38],
              fill=(110, 115, 130))
    d.ellipse([x + w * 0.55, y + h * 0.14, x + w * 0.85, y + h * 0.45],
              fill=(90, 95, 110))
    d.polygon([(x + w * 0.48, y + h * 0.42), (x + w * 0.40, y + h * 0.72),
               (x + w * 0.50, y + h * 0.72), (x + w * 0.42, y + h * 0.95)],
              fill=(255, 220, 60))
    for i in range(3):
        xx = x + w * (0.15 + i * 0.28)
        d.line([(xx, y + h * 0.62), (xx - 3, y + h * 0.80),
                (xx + 2, y + h * 0.80), (xx - 2, y + h * 0.95)],
               fill=(80, 140, 200), width=2)


def scene_cricket(d, x, y, w, h):
    _sky(d, x, y, w, h, (215, 230, 200), (170, 200, 140))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(95, 155, 75))
    d.rectangle([x + w * 0.12, y + h * 0.55, x + w * 0.88, y + h],
                fill=(225, 205, 155))
    for i in range(3):
        sx = x + w * (0.16 + i * 0.04)
        d.rectangle([sx, y + h * 0.62, sx + 2, y + h * 0.82],
                    fill=(245, 225, 145))
    d.ellipse([x + w * 0.70, y + h * 0.22, x + w * 0.80, y + h * 0.32],
              fill=(255, 255, 255), outline=(180, 180, 180))
    d.line([(x + w * 0.52, y + h * 0.18), (x + w * 0.38, y + h * 0.58)],
           fill=(190, 150, 95), width=5)


def scene_clinic(d, x, y, w, h):
    _sky(d, x, y, w, h, (235, 240, 245), (210, 220, 230))
    base = y + h - 4
    d.rectangle([x + w * 0.12, base - h * 0.55, x + w * 0.88, base],
                fill=(255, 255, 255), outline=(120, 120, 120))
    d.rectangle([x + w * 0.42, base - h * 0.55, x + w * 0.58, base - h * 0.30],
                fill=(220, 60, 60))
    d.rectangle([x + w * 0.47, base - h * 0.50, x + w * 0.53, base - h * 0.35],
                fill=(255, 255, 255))
    d.rectangle([x + w * 0.44, base - h * 0.47, x + w * 0.56, base - h * 0.38],
                fill=(255, 255, 255))
    d.polygon([(x + w * 0.30, base - h * 0.30), (x + w * 0.70, base - h * 0.30),
               (x + w * 0.60, base - h * 0.10), (x + w * 0.40, base - h * 0.10)],
              fill=(200, 200, 205))
    d.ellipse([x + w * 0.82, y + 5, x + w * 0.94, y + 17], fill=(255, 220, 60))


def scene_church(d, x, y, w, h):
    _sky(d, x, y, w, h, (30, 30, 50), (90, 60, 60))
    base = y + h - 4
    d.rectangle([x + w * 0.20, base - h * 0.50, x + w * 0.80, base],
                fill=(220, 205, 180), outline=(140, 120, 95))
    d.polygon([(x + w * 0.20, base - h * 0.50), (x + w * 0.50, base - h * 0.85),
               (x + w * 0.80, base - h * 0.50)], fill=(150, 60, 45))
    d.rectangle([x + w * 0.47, base - h * 0.95, x + w * 0.53, base - h * 0.78],
                fill=(200, 180, 140))
    d.rectangle([x + w * 0.43, base - h * 0.88, x + w * 0.57, base - h * 0.84],
                fill=(200, 180, 140))
    d.polygon([(x + w * 0.30, base - h * 0.55), (x + w * 0.36, base - h * 0.30),
               (x + w * 0.42, base - h * 0.55)], fill=(255, 160, 40))
    d.polygon([(x + w * 0.60, base - h * 0.50), (x + w * 0.66, base - h * 0.28),
               (x + w * 0.72, base - h * 0.50)], fill=(255, 120, 30))


def scene_elephant(d, x, y, w, h):
    _sky(d, x, y, w, h, (250, 225, 170), (235, 200, 140))
    d.ellipse([x + w - 22, y + 4, x + w - 8, y + 18], fill=(255, 240, 180))
    base = y + h - 4
    d.ellipse([x + w * 0.22, base - h * 0.55, x + w * 0.68, base - h * 0.05],
              fill=(140, 135, 145))
    d.ellipse([x + w * 0.62, base - h * 0.48, x + w * 0.82, base - h * 0.18],
              fill=(140, 135, 145))
    d.ellipse([x + w * 0.58, base - h * 0.62, x + w * 0.70, base - h * 0.42],
              fill=(155, 150, 160))
    d.rectangle([x + w * 0.78, base - h * 0.35, x + w * 0.86, base - h * 0.05],
                fill=(140, 135, 145))
    d.rectangle([x + w * 0.28, base - h * 0.12, x + w * 0.34, base],
                fill=(140, 135, 145))
    d.rectangle([x + w * 0.56, base - h * 0.12, x + w * 0.62, base],
                fill=(140, 135, 145))
    d.ellipse([x + w * 0.76, base - h * 0.40, x + w * 0.79, base - h * 0.36],
              fill=(20, 20, 20))


def scene_protest(d, x, y, w, h):
    _sky(d, x, y, w, h, (200, 200, 205), (235, 235, 235))
    base = y + h - 4
    for i, cx in enumerate([0.18, 0.42, 0.66, 0.86]):
        px = x + w * cx
        d.ellipse([px - 4, base - h * 0.55, px + 4, base - h * 0.45],
                  fill=(60, 50, 45))
        d.polygon([(px - 5, base - h * 0.45), (px + 5, base - h * 0.45),
                   (px + 3, base - h * 0.10), (px - 3, base - h * 0.10)],
                  fill=(40 + i * 30, 60, 90 + i * 20))
        d.rectangle([px - 5, base - h * 0.10, px + 5, base], fill=(40, 35, 30))
    d.ellipse([x + w * 0.30, y + h * 0.10, x + w * 0.48, y + h * 0.28],
              fill=(215, 215, 220))
    d.ellipse([x + w * 0.55, y + h * 0.05, x + w * 0.75, y + h * 0.25],
              fill=(225, 225, 230))
    d.rectangle([x + w * 0.08, y + h * 0.30, x + w * 0.30, y + h * 0.42],
                fill=(255, 255, 255), outline=(120, 120, 120))
    d.rectangle([x + w * 0.08, y + h * 0.34, x + w * 0.30, y + h * 0.38],
                fill=RED)


def scene_paris(d, x, y, w, h):
    _sky(d, x, y, w, h, (240, 220, 200), (200, 180, 160))
    base = y + h - 4
    d.polygon([(x + w * 0.42, base), (x + w * 0.50, y + h * 0.08),
               (x + w * 0.58, base)], fill=(70, 70, 78))
    d.rectangle([x + w * 0.44, base - h * 0.35, x + w * 0.56, base - h * 0.28],
                fill=(240, 220, 200))
    d.rectangle([x + w * 0.38, base - h * 0.12, x + w * 0.62, base - h * 0.05],
                fill=(90, 90, 98))
    bars = [0.5, 0.38, 0.62, 0.45, 0.70]
    bw = w * 0.09
    for i, v in enumerate(bars):
        bx = x + w * 0.68 + i * bw
        bh = v * (h - 14)
        col = RED if i == len(bars) - 1 else (60, 90, 160)
        d.rectangle([bx, base - bh, bx + bw * 0.7, base], fill=col)


def scene_tokyo(d, x, y, w, h):
    _sky(d, x, y, w, h, (245, 240, 235), (225, 215, 205))
    cx, cy, r = x + w * 0.30, y + h * 0.52, min(w, h) * 0.36
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(250, 250, 250),
              outline=(60, 60, 60), width=2)
    for ang in (135, 45, -45):
        px = cx + r * 0.62 * math.cos(math.radians(ang))
        py = cy + r * 0.62 * math.sin(math.radians(ang))
        d.line([(cx, cy), (px, py)], fill=RED, width=2)
    d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=(60, 60, 60))
    d.rectangle([x + w * 0.62, y + h * 0.15, x + w * 0.92, y + h * 0.85],
                fill=(240, 240, 240), outline=(120, 120, 120))
    d.line([(x + w * 0.66, y + h * 0.30), (x + w * 0.88, y + h * 0.22)],
           fill=RED, width=2)
    d.text((x + w * 0.66, y + h * 0.48), "50.9", font=F_SANS_B(8), fill=INK)


def scene_eustars(d, x, y, w, h):
    _sky(d, x, y, w, h, (30, 60, 140), (50, 90, 180))
    cx, cy, r = x + w * 0.32, y + h * 0.52, min(w, h) * 0.36
    for i in range(12):
        ang = math.radians(i * 30 - 90)
        px = cx + r * 0.85 * math.cos(ang)
        py = cy + r * 0.85 * math.sin(ang)
        d.polygon([(px, py - 3), (px + 1, py + 1), (px + 3, py + 1),
                   (px + 1.5, py + 2.5), (px + 2, py + 5), (px, py + 3.5),
                   (px - 2, py + 5), (px - 1.5, py + 2.5), (px - 3, py + 1),
                   (px - 1, py + 1)], fill=GOLD)
    d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=GOLD)
    d.rectangle([x + w * 0.62, y + h * 0.20, x + w * 0.92, y + h * 0.80],
                fill=(255, 255, 255), outline=(120, 120, 120))
    d.text((x + w * 0.66, y + h * 0.24), "6.6%", font=F_SANS_B(9), fill=NAVY)
    d.line([(x + w * 0.66, y + h * 0.68), (x + w * 0.88, y + h * 0.58)],
           fill=RED, width=2)


def scene_food(d, x, y, w, h):
    _sky(d, x, y, w, h, (235, 225, 200), (215, 200, 170))
    base = y + h - 4
    d.rectangle([x + w * 0.15, base - h * 0.40, x + w * 0.85, base],
                fill=(150, 110, 60), outline=(100, 70, 30))
    for i in range(5):
        sx = x + w * (0.20 + i * 0.13)
        d.rectangle([sx, base - h * 0.60, sx + w * 0.07, base - h * 0.40],
                    fill=(220, 180, 100))
    d.ellipse([x + w * 0.70, y + h * 0.10, x + w * 0.88, y + h * 0.32],
              fill=(200, 60, 50))
    ex = x + w * 0.79
    d.rectangle([ex - 1, y + h * 0.15, ex + 1, y + h * 0.25],
                fill=(255, 255, 255))
    d.rectangle([ex - 1, y + h * 0.27, ex + 1, y + h * 0.29],
                fill=(255, 255, 255))


def scene_passport(d, x, y, w, h):
    _sky(d, x, y, w, h, (200, 215, 235), (235, 240, 245))
    d.rectangle([x + w * 0.30, y + h * 0.10, x + w * 0.72, y + h * 0.90],
                fill=(20, 60, 120), outline=(10, 40, 80))
    d.ellipse([x + w * 0.44, y + h * 0.22, x + w * 0.58, y + h * 0.42],
              outline=GOLD, width=2)
    for i in range(12):
        ang = math.radians(i * 30)
        px = x + w * 0.51 + 7 * math.cos(ang)
        py = y + h * 0.32 + 7 * math.sin(ang)
        d.ellipse([px - 1, py - 1, px + 1, py + 1], fill=GOLD)
    d.line([(x + w * 0.36, y + h * 0.55), (x + w * 0.66, y + h * 0.55)],
           fill=GOLD, width=2)
    d.line([(x + w * 0.36, y + h * 0.65), (x + w * 0.66, y + h * 0.65)],
           fill=GOLD, width=2)
    d.polygon([(x + w * 0.76, y + h * 0.55), (x + w * 0.88, y + h * 0.62),
               (x + w * 0.76, y + h * 0.72)], fill=(21, 128, 61))


def scene_odi(d, x, y, w, h):
    _sky(d, x, y, w, h, (215, 230, 200), (170, 200, 140))
    d.rectangle([x, y + h * 0.60, x + w, y + h], fill=(95, 155, 75))
    d.rectangle([x + w * 0.10, y + h * 0.60, x + w * 0.90, y + h],
                fill=(225, 205, 155))
    for i in range(3):
        sx = x + w * (0.16 + i * 0.035)
        d.rectangle([sx, y + h * 0.66, sx + 2, y + h * 0.84],
                    fill=(245, 225, 145))
    d.ellipse([x + w * 0.68, y + h * 0.28, x + w * 0.78, y + h * 0.38],
              fill=(255, 255, 255), outline=(180, 180, 180))
    d.line([(x + w * 0.55, y + h * 0.20), (x + w * 0.40, y + h * 0.60)],
           fill=(190, 150, 95), width=6)
    d.line([(x + w * 0.55, y + h * 0.20), (x + w * 0.60, y + h * 0.10)],
           fill=(150, 110, 70), width=3)
    d.text((x + w * 0.80, y + h * 0.48), "6",
           font=F_SANS_B(max(8, int(h * 0.45))), fill=RED)


SCENES = {
    "train": scene_train, "ledger": scene_ledger, "quake": scene_quake,
    "un": scene_un, "boat": scene_boat, "kyiv": scene_kyiv,
    "reel": scene_reel, "capitol": scene_capitol,
    "satellite": scene_satellite, "parliament": scene_parliament,
    "derrick": scene_derrick, "storm": scene_storm,
    "cricket": scene_cricket, "clinic": scene_clinic,
    "church": scene_church, "elephant": scene_elephant,
    "protest": scene_protest, "paris": scene_paris, "tokyo": scene_tokyo,
    "eustars": scene_eustars, "food": scene_food,
    "passport": scene_passport, "odi": scene_odi,
}

# ---------------------------------------------------------------- map
# Coarse stylised continent outlines (lon/lat pairs).
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-120, 72), (-100, 73), (-85, 73),
     (-70, 70), (-60, 55), (-55, 47), (-65, 42), (-75, 35),
     (-80, 30), (-90, 28), (-97, 25), (-105, 22), (-112, 28),
     (-120, 35), (-125, 42), (-128, 50), (-140, 58), (-155, 60),
     (-165, 62)],
    # Greenland
    [(-55, 60), (-45, 60), (-35, 65), (-25, 70), (-40, 76),
     (-55, 76), (-60, 70)],
    # South America
    [(-80, 10), (-70, 12), (-60, 8), (-50, 0), (-40, -5), (-35, -10),
     (-40, -22), (-48, -28), (-55, -35), (-65, -42), (-70, -52),
     (-73, -45), (-72, -30), (-75, -18), (-80, -8), (-81, 0)],
    # Africa
    [(-17, 15), (-10, 30), (-5, 35), (10, 37), (22, 32), (30, 31),
     (35, 27), (42, 15), (48, 11), (51, 10), (44, 0), (40, -12),
     (35, -22), (30, -30), (22, -34), (16, -28), (13, -18), (11, -5),
     (9, 4), (-6, 5), (-14, 9)],
    # Eurasia
    [(-10, 36), (-9, 43), (-2, 48), (-5, 50), (0, 51), (5, 54), (8, 57),
     (12, 59), (18, 56), (22, 58), (28, 61), (35, 65), (45, 68),
     (55, 69), (65, 72), (75, 73), (90, 75), (110, 76), (130, 72),
     (150, 70), (170, 66), (178, 64), (168, 60), (158, 54), (150, 45),
     (140, 40), (134, 35), (128, 34), (122, 38), (118, 30), (108, 22),
     (104, 16), (100, 10), (97, 14), (92, 20), (88, 22), (84, 18),
     (80, 13), (77, 8), (74, 14), (70, 20), (66, 24), (60, 25),
     (54, 26), (50, 29), (47, 30), (42, 29), (38, 31), (36, 36),
     (30, 36), (26, 38), (22, 40), (18, 42), (14, 44), (10, 44),
     (6, 43), (2, 41), (-2, 37), (-6, 36)],
    # Australia
    [(114, -22), (114, -32), (118, -35), (126, -32), (132, -32),
     (136, -35), (140, -38), (146, -39), (150, -37), (153, -30),
     (150, -22), (146, -19), (142, -14), (140, -11), (136, -12),
     (132, -12), (128, -14), (124, -16), (120, -19)],
    # SE Asia islands (stylised)
    [(95, 5), (100, 0), (105, -5), (112, -8), (118, -10), (124, -9),
     (128, -4), (125, 1), (120, 5), (114, 4), (108, 2), (102, 5)],
    # UK
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (0, 55), (1, 51)],
    # Japan
    [(130, 31), (133, 34), (137, 35), (140, 38), (142, 42), (144, 44),
     (141, 45), (139, 40), (136, 37), (132, 33)],
]

# display lon/lat per pinned story (slightly nudged where geography crowds)
MAIN_PINS = {
    1: (116, 40), 2: (-96, 41), 3: (-172, 52), 5: (-17, 20),
    8: (-79, 37), 9: (51, 36), 10: (80, 32), 11: (59, 24),
    12: (-119, 34), 13: (77, 12), 16: (24, -22), 17: (-68, -16),
    19: (140, 36), 21: (-70, 44), 23: (90, 24),
}
# hand-placed inset positions (box-local px, box 120x50; two rows of
# four pins, title on top; min pairwise distance ~19 px)
INSET_PINS = {
    7: (18, 22), 18: (44, 22), 20: (70, 22), 6: (96, 22),
    22: (30, 38), 4: (58, 38), 15: (86, 38), 14: (106, 38),
}


def draw_pin(d, cx, cy, n, r=6):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED,
              outline=(255, 255, 255))
    f = F_SANS_B(7 if n < 10 else 6)
    t = str(n)
    d.text((cx - text_w(f, t) / 2, cy - 5), t, font=f, fill=(255, 255, 255))


def draw_map(d, x, y, w, h, report):
    d.rectangle([x, y, x + w, y + h], fill=OCEAN, outline=BORDER)
    title = "WHERE IT HAPPENED — PINS ARE STORIES 1–23"
    tf = F_SANS_B(10)
    assert text_w(tf, title) <= w - 8, "map title too wide"
    d.text((x + 4, y + 3), title, font=tf, fill=NAVY)
    mx, my, mw, mh = x + 3, y + 17, w - 6, h - 20

    def ll_to_xy(lon, lat):
        px = mx + (lon + 180) / 370.0 * mw
        py = my + (82 - lat) / 140.0 * mh
        return px, py

    for poly in CONTINENTS:
        pts = [ll_to_xy(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_EDGE)
    pts = {}
    for n, (lon, lat) in MAIN_PINS.items():
        px, py = ll_to_xy(lon, lat)
        pts[n] = (px, py)
    keys = sorted(pts)
    mind = 1e9
    minpair = None
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            a, b = pts[keys[i]], pts[keys[j]]
            dist = ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5
            if dist < mind:
                mind, minpair = dist, (keys[i], keys[j])
    assert mind >= 12, "main-map pins too close: %s at %.1f px" % (minpair, mind)
    report["map_min_pin_distance"] = round(mind, 1)
    report["map_min_pin_pair"] = minpair
    for n, (px, py) in pts.items():
        draw_pin(d, px, py, n)
    # Europe & Med inset, bottom-left over open Pacific (hides no pin:
    # California sits above it, La Paz sits right of it, Aleutians above).
    # Compact 2-row layout: the map row here is only ~112 px tall, so a
    # 77 px inset would swallow pins 3 and 12; the 50 px box keeps the
    # inset top below pin 12's bottom with ~4 px to spare.
    ix, iy, iw, ih = mx, my + mh - 50, 120, 50
    d.rectangle([ix, iy, ix + iw, iy + ih], fill=(255, 255, 255),
                outline=BORDER)
    d.text((ix + 4, iy + 2), "EUROPE & THE MED", font=F_SANS_B(8),
           fill=NAVY)
    ipt = {}
    for n, (px, py) in INSET_PINS.items():
        ipt[n] = (ix + px, iy + py)
    ikeys = sorted(ipt)
    mind2 = 1e9
    minpair2 = None
    for i in range(len(ikeys)):
        for j in range(i + 1, len(ikeys)):
            a, b = ipt[ikeys[i]], ipt[ikeys[j]]
            dist = ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5
            if dist < mind2:
                mind2, minpair2 = dist, (ikeys[i], ikeys[j])
    assert mind2 >= 11, "inset pins too close: %s at %.1f px" % (minpair2, mind2)
    report["inset_min_pin_distance"] = round(mind2, 1)
    report["inset_min_pin_pair"] = minpair2
    for n, (px, py) in ipt.items():
        draw_pin(d, px, py, n, r=5)


# ---------------------------------------------------------------- sections
def badge(d, x, y, text, h=12):
    f = F_SANS_B(8)
    w = text_w(f, text) + 10
    col = GREEN if text == "CONFIRMED" else BLUE
    d.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=col)
    d.text((x + 5, y + 1), text, font=f, fill=(255, 255, 255))
    return w


def draw_lead(d, x, y, w, h, item):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=BORDER)
    sx, sy, sw, sh = x + 2, y + 2, w - 4, 26
    SCENES[item["scene"]](d, sx, sy, sw, sh)
    d.rectangle([sx, sy, sx + sw, sy + sh], outline=BORDER)
    cy = y + 30
    kf = F_SANS_B(11)
    kick = "%d · %s · %s" % (item["n"], item["tag"], item["place"])
    assert text_w(kf, kick) <= w - 10, "lead kicker too wide: %r" % kick
    d.text((x + 5, cy), kick, font=kf, fill=RED)
    cy += 14
    hf = F_SANS_B(17)
    lines = fit_lines(hf, item["headline"], w - 10, 2,
                      "lead %d headline" % item["n"])
    cy = draw_lines(d, lines, x + 5, cy, hf, INK, 18)
    cy += 1
    df = F_SANS(11)
    dlines = fit_lines(df, item["deck"], w - 10, 2, "lead %d deck" % item["n"])
    cy = draw_lines(d, dlines, x + 5, cy, df, (50, 50, 50), 12)
    cy += 1
    wf = F_SANS(10)
    why = "WHY IT MATTERS  " + item["why"]
    wlines = fit_lines(wf, why, w - 10, 1, "lead %d why" % item["n"])
    cy = draw_lines(d, wlines, x + 5, cy, wf, RED, 12)
    cy += 2
    sf = F_SANS(9)
    src = "Source: " + item["source"]
    bw = badge(d, x + w - 5 - (text_w(F_SANS_B(8), item["badge"]) + 10),
               cy, item["badge"])
    assert text_w(sf, src) <= w - 10 - bw - 6, "lead %d source collides" % item["n"]
    d.text((x + 5, cy + 1), src, font=sf, fill=MUTED)
    cy += 12
    assert cy <= y + h, "lead %d overflows card by %d px" % (item["n"], cy - y - h)
    return cy


def draw_brief(d, x, y, w, h, item):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=BORDER)
    sx, sy, sw, sh = x + 1, y + 1, w - 2, 24
    SCENES[item["scene"]](d, sx, sy, sw, sh)
    d.rectangle([sx, sy, sx + sw, sy + sh], outline=BORDER)
    cy = y + 27
    kf = F_SANS_B(9)
    kick = "%d · %s · %s" % (item["n"], item["tag"], item["place"])
    assert text_w(kf, kick) <= w - 8, "brief %d kicker too wide: %r" % (
        item["n"], kick)
    d.text((x + 4, cy), kick, font=kf, fill=RED)
    cy += 12
    hf = F_SANS_B(15)
    lines = fit_lines(hf, item["headline"], w - 8, 2,
                      "brief %d headline" % item["n"])
    cy = draw_lines(d, lines, x + 4, cy, hf, INK, 16)
    cy += 1
    df = F_SANS(10)
    dlines = fit_lines(df, item["deck"], w - 8, 2, "brief %d deck" % item["n"])
    cy = draw_lines(d, dlines, x + 4, cy, df, (50, 50, 50), 12)
    cy += 2
    sf = F_SANS(8)
    src = item["source"]
    bw = badge(d, x + w - 4 - (text_w(F_SANS_B(8), item["badge"]) + 10),
               cy, item["badge"], h=11)
    assert text_w(sf, src) <= w - 8 - bw - 4, "brief %d source collides" % item["n"]
    d.text((x + 4, cy + 1), src, font=sf, fill=MUTED)
    cy += 11
    assert cy <= y + h, "brief %d overflows card by %d px" % (
        item["n"], cy - y - h)
    return cy


def render():
    report = {"stories": 3 + len(BRIEFS) + len(ONE_LINERS),
              "regions": len(REGIONS),
              "pictured": 3 + len(BRIEFS)}
    assert report["stories"] == 51, report["stories"]
    assert sum(n for n, _, _ in REGIONS) == 51, "region counts != 51"
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    y = 0
    # top strip
    d.rectangle([0, y, W, y + 18], fill=NAVY)
    d.text((MARGIN + 6, y + 2), "THE WORLD IN ONE DAY", font=F_SANS_B(12),
           fill=GOLD)
    strip = "51 STORIES · 10 REGIONS · 23 DRAWN SCENES"
    sf = F_SANS_B(12)
    d.text((W - MARGIN - 6 - text_w(sf, strip), y + 2), strip, font=sf,
           fill=GOLD)
    y += 18
    # masthead
    title = "THURSDAY 3 DECEMBER 2026"
    tsize = 46
    while tsize > 40 and text_w(F_SERIF_B(tsize), title) > CW - 10:
        tsize -= 1
    tf = F_SERIF_B(tsize)
    d.text(((W - text_w(tf, title)) / 2, y + 2), title, font=tf, fill=INK)
    report["masthead_pt"] = tsize
    y += 42
    sub = "Kim in Beijing  ·  Buffett dies at 96  ·  Alaska quake M7.5"
    suf = F_SANS_B(13)
    assert text_w(suf, sub) <= CW
    d.text(((W - text_w(suf, sub)) / 2, y + 1), sub, font=suf, fill=RED)
    y += 18
    # region chips
    chip_f = F_SANS_B(10)
    widths = [text_w(chip_f, "%s %d" % (name, n)) + 16 for n, name, _ in REGIONS]
    total = sum(widths) + 6 * (len(REGIONS) - 1)
    assert total <= CW, "region chips too wide: %d" % total
    report["chips_total_px"] = total
    cx = MARGIN + (CW - total) / 2
    for (n, name, col), wdt in zip(REGIONS, widths):
        d.rounded_rectangle([cx, y, cx + wdt, y + 16], radius=8, fill=col)
        d.text((cx + 8, y + 1), "%s %d" % (name, n), font=chip_f,
               fill=(255, 255, 255))
        cx += wdt + 6
    y += 19
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=NAVY, width=2)
    y += 4
    # leads
    lead_h = 132
    lw = (CW - 2 * 11) // 3
    for i, item in enumerate(LEADS):
        draw_lead(d, MARGIN + i * (lw + 11), y, lw, lead_h, item)
    y += lead_h + 2
    # stats strip
    d.rectangle([MARGIN, y, W - MARGIN, y + 27], fill=NAVY)
    cell = CW / len(STATS)
    for i, (label, num) in enumerate(STATS):
        x0 = MARGIN + i * cell
        nf = F_SANS_B(16)
        d.text((x0 + (cell - text_w(nf, num)) / 2, y + 1), num, font=nf,
               fill=GOLD)
        lf = F_SANS_B(8)
        assert text_w(lf, label) <= cell - 6, "stat label too wide: %r" % label
        d.text((x0 + (cell - text_w(lf, label)) / 2, y + 17), label,
               font=lf, fill=(255, 255, 255))
        if i:
            d.line([(x0, y + 3), (x0, y + 24)], fill=(90, 110, 160))
    y += 27 + 2
    # brief grid header
    d.text((MARGIN, y), "THE DAY IN TWENTY", font=F_SANS_B(14), fill=INK)
    rh = "STORIES 4–23"
    d.text((W - MARGIN - text_w(F_SANS_B(11), rh), y + 2), rh,
           font=F_SANS_B(11), fill=RED)
    y += 12
    # brief grid 5 x 4
    bw = (CW - 4 * 10) // 5
    bh = 110
    for r in range(4):
        for c in range(5):
            item = BRIEFS[r * 5 + c]
            draw_brief(d, MARGIN + c * (bw + 10), y + r * bh, bw, bh, item)
    y += 4 * bh + 1
    # also-today strip
    d.text((MARGIN, y), "ALSO TODAY", font=F_SANS_B(12), fill=INK)
    d.text((W - MARGIN - text_w(F_SANS_B(10), "STORIES 24–51"), y + 1),
           "STORIES 24–51", font=F_SANS_B(10), fill=RED)
    y += 12
    ol_b = F_SANS_B(10)
    ol_r = F_SANS(10)
    col_w = (CW - 20) // 2
    for i, item in enumerate(ONE_LINERS):
        row, col = divmod(i, 2)
        ox = MARGIN + col * (col_w + 20)
        oy = y + row * 11.5
        pre = "%d %s — " % (24 + i, item["place"])
        head = item["head"]
        assert text_w(ol_b, pre) + text_w(ol_r, head) <= col_w, (
            "one-liner %d too wide: %r" % (24 + i, head))
        d.text((ox, oy), pre, font=ol_b, fill=RED)
        d.text((ox + text_w(ol_b, pre), oy), head, font=ol_r, fill=INK)
    y += 14 * 11.5 + 2
    # map + date check row (takes the remaining height above the footer)
    footer_y = H - 16
    row_h = footer_y - y - 4
    assert row_h >= 100, "map row squeezed to %d px" % row_h
    report["map_row_height"] = row_h
    map_w = 478
    draw_map(d, MARGIN, y, map_w, row_h, report)
    dx = MARGIN + map_w + 12
    dw = W - MARGIN - dx
    d.rectangle([dx, y, dx + dw, y + row_h], fill=CARD, outline=BORDER)
    d.text((dx + 6, y + 3), "DATE CHECK", font=F_SANS_B(12), fill=RED)
    cy = y + 20
    bf = F_SANS_B(10)
    tf2 = F_SANS(10)
    for item in DATE_CHECK:
        lead, body = item["lead"], item["body"]
        # wrap with the lead measured in its bold font, so the drawn
        # first line (bold lead + regular rest) never overflows
        words = body.split(" ")
        lines = []  # (lead_or_None, text_after_lead)
        cur = lead
        cur_w = text_w(bf, lead)
        for wd in words:
            add = wd if cur == lead else " " + wd
            wdt = text_w(tf2, add)
            if cur_w + wdt <= dw - 12 or cur == lead:
                cur += add
                cur_w += wdt
            else:
                lines.append((lead if not lines else None, cur))
                cur, cur_w = wd, text_w(tf2, wd)
        lines.append((lead if not lines else None, cur))
        for lead_part, ln in lines:
            if lead_part:
                d.text((dx + 6, cy), lead_part, font=bf, fill=RED)
                rest = ln[len(lead_part):]
                d.text((dx + 6 + text_w(bf, lead_part), cy), rest,
                       font=tf2, fill=INK)
            else:
                d.text((dx + 6, cy), ln, font=tf2, fill=INK)
            cy += 11
        cy += 1
    assert cy <= y + row_h - 2, "DATE CHECK overflows by %d px" % (
        cy - y - row_h)
    report["date_check_end_y"] = cy
    y = footer_y
    # footer sources line
    foot = ("Sources: Reuters, KCNA, AP, BBC, AFP, UN, USGS, NWS, "
            "Washington Post, The Hindu, ESPNcricinfo, Berkshire Hathaway, "
            "UNESCO, Copernicus. Drawn scenes — no AI images.")
    ff = F_SANS(9)
    assert text_w(ff, foot) <= CW
    d.text((MARGIN, y + 3), foot, font=ff, fill=MUTED)
    report["content_end_y"] = y + 16
    return img, report


def main():
    img, report = render()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG")
    report["entry_bytes"] = os.path.getsize(out)
    report["entry_size"] = img.size
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "build-report.json"), "w") as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
