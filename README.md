# The World in One Day — Thursday 3 December 2026

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/Huntter12/news-image-20261203-entry-v3/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/Huntter12/news-image-20261203-entry-v3/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**news-image-20261203 · v3** — a newspaper front page that sums up
Thursday 3 December 2026 in one image: **51 verified stories, 10
regions, 23 drawn scenes** (3 pictured leads + 20 pictured briefs),
plus a 28-item "ALSO TODAY" strip, a pin map, and a DATE CHECK box.
It builds on v2 (35 stories, 8 regions) by adding 16 more verified
stories — including the 3 December daytime strikes on Kyiv (25
killed across Ukraine, German embassy and National Opera hit) — and
two more regions (South America grows to 3, South-East Asia joins
with Bangkok).

![entry](entry.png)

## What is on the page

- **Leads:** Kim Jong Un arrives in Beijing by armoured train for his
  first state visit to China in 15 years · Warren Buffett dies aged 96
  · a magnitude 7.5 earthquake strikes near Alaska's Aleutian Islands.
- **The day in twenty:** the UN war-crimes finding on Lebanon, 224
  migrants dead off Mauritania, strikes on Kyiv, Michael Caine dies,
  the House votes 419–4 to force out Epstein files, Iran–Starlink,
  India's Delimitation Bill, Brent above $96, the California storm,
  the India–NZ Test draw, two MSF staff killed in Gaza, settlers
  torching West Bank churches, 41 elephants dead in the Kalahari, the
  La Paz transport strike, French poverty at its highest since 1996,
  Japan's PMI at a six-month low, eurozone joblessness at 6.6%, the US
  threatening UN food-agency funds, Cyprus joining Schengen, and
  South Africa's ODI win in Bangladesh.
- **Also today:** twenty-eight more verified one-liners, from the
  Barcelona blaze to a kindergarten hit in Tambov — including the
  Senate passing the Epstein bill, the Supreme Court splitting on
  assault-weapons bans, MLB locking out its players, and Thai
  traditional dress joining UNESCO's heritage list.
- **DATE CHECK:** items that are *not* 3 December news (the Estonia
  border closure, the Mexico quake, the Myanmar bus crash, the
  Wallis Annenberg crossing opening, and more) are labelled with
  their true dates instead of being presented as today's news.

Every story carries a named source (Reuters, AP, BBC, AFP, KCNA,
UN, USGS, NWS, Washington Post, The Hindu, ESPNcricinfo, UNESCO,
Copernicus, and others) and a badge: CONFIRMED = official count or
several outlets, REPORTED = a named outlet. The full verified list,
with sources and region counts, is in [stories.md](stories.md).

## How it is made

`build.py` (stdlib + Pillow) draws the whole page in code — every
scene is a hand-drawn pictogram, no AI images, no network at runtime.
Layout is assertion-driven: every headline, deck, source, pin
distance and the DATE CHECK box are measured in code, so nothing can
overflow, overlap, or clip. `main.py` (stdlib only) copies the
rendered `entry.png` to `$MAKEFUN_OUTPUT_DIR`. Running `build.py`
twice produces a byte-identical image.

## How to run & test

```sh
python3 build.py        # renders entry.png (1024x1024, deterministic)
python3 main.py         # copies entry.png to $MAKEFUN_OUTPUT_DIR
# verify determinism:
rm -rf /tmp/out1 /tmp/out2 && mkdir -p /tmp/out1 /tmp/out2
MAKEFUN_OUTPUT_DIR=/tmp/out1 python3 main.py
MAKEFUN_OUTPUT_DIR=/tmp/out2 python3 main.py
md5sum /tmp/out1/entry.png /tmp/out2/entry.png entry.png
# expected: 8c99a902abacfa041fba930781bb64d2 on all three, 254440 bytes
```
