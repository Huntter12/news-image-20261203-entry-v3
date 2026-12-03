# The World in One Day — Thursday 3 December 2026

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/Huntter12/news-image-20261203-entry-v3/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/Huntter12/news-image-20261203-entry-v3/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**Entry v3 for news-image-20261203** — one 1024×1024 front page
carrying the whole of Thursday 3 December 2026: **51 stories that
check out, 10 regions, 23 hand-drawn scenes**. Three pictured leads
sit above twenty pictured briefs, a twenty-eight-item "ALSO TODAY"
column, a world map with numbered pins, and a DATE CHECK panel that
keeps non-3-December items honestly dated.

This version grows out of v2 (35 stories, 8 regions). Sixteen further
stories were verified and added — among them the daytime strikes on
Kyiv on 3 December itself (25 people killed across Ukraine, the
German embassy and the National Opera damaged), the Senate sending
the Epstein bill to the President, the Supreme Court dividing over
assault-weapons bans, and Thai traditional dress entering UNESCO's
heritage list. South-East Asia joins the regions, and South America
grows to three stories.

![entry](entry.png)

## Reading the page

- **Leads (top row):** Kim Jong Un's armoured train rolls into
  Beijing for a first state visit to China in fifteen years · Warren
  Buffett dies at 96 · a magnitude 7.5 quake shakes Alaska's
  Aleutian Islands and sets off a tsunami warning.
- **The day in twenty:** the UN's war-crimes finding on Lebanon ·
  224 migrants dead off Mauritania · strikes damaging the British
  envoy's residence in Kyiv · Michael Caine dies at 93 · the House
  voting 419–4 to force out Epstein files · Iran and Starlink ·
  India's Delimitation Bill · Brent crude over $96 · the Southern
  California storm · the India–New Zealand Test drawn · two MSF
  workers killed in Gaza · settlers burning West Bank churches · 41
  elephants dead in the Kalahari · tear gas in La Paz · French
  poverty at its highest since 1996 · Japan's services PMI at a
  six-month low · eurozone joblessness at 6.6% · the US threatening
  UN food-agency funding · Cyprus approved for Schengen · South
  Africa's ODI win in Bangladesh.
- **Also today (28 one-liners):** the Barcelona blaze, the Falklands
  tribunal, the November 2°C milestone, MLB's lockout, the EU
  boarding a suspected Russian shadow-fleet tanker, and more — each
  with its place and a named source in [stories.md](stories.md).
- **DATE CHECK (bottom right):** the Estonia border closure, the
  Mexico quake, the Myanmar bus crash, the Wallis Annenberg crossing
  opening and other tempting items are labelled with their real
  dates, not presented as 3 December news.

Badges mean: CONFIRMED — an official count or several outlets;
REPORTED — a named outlet. Sources named on the page include
Reuters, AP, BBC, AFP, KCNA, the UN, USGS, NWS, the Washington
Post, The Hindu, ESPNcricinfo, UNESCO and Copernicus.

## Building it

`build.py` (standard library + Pillow) paints the entire page from
code: every scene is a small pictogram drawn with rectangles,
polygons and arcs — no generated images, no network calls while it
runs. The layout polices itself: headlines, decks, sources, pin
gaps and the DATE CHECK panel are all measured in code, and the
build fails loudly if anything would overflow, overlap or clip.
`main.py` (standard library only) copies the finished `entry.png`
into `$MAKEFUN_OUTPUT_DIR`. Two runs of `build.py` give a
byte-identical image.

```sh
python3 build.py        # renders entry.png (1024x1024, deterministic)
python3 main.py         # copies entry.png to $MAKEFUN_OUTPUT_DIR
# determinism check:
rm -rf /tmp/out1 /tmp/out2 && mkdir -p /tmp/out1 /tmp/out2
MAKEFUN_OUTPUT_DIR=/tmp/out1 python3 main.py
MAKEFUN_OUTPUT_DIR=/tmp/out2 python3 main.py
md5sum /tmp/out1/entry.png /tmp/out2/entry.png entry.png
# expect 8c99a902abacfa041fba930781bb64d2 on all three, 254440 bytes
```
