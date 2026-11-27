# The World in One Day — 26 November 2026

[![News image 26 Nov 2026](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![Rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b157-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![Reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b157-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126)

One image that sums up Thursday 26 November 2026: **50 stories from
10 regions** — 3 heroes, 10 cards, and 37 more stories in the ALSO list.

## The day in three heroes

1. **Macy's 100th Thanksgiving Parade grounded by storm [C]** — postponed
   for the first time ever over weather; gusts hit 60 mph, and the parade
   moves to Saturday 28 Nov, 08:30 ET. Philadelphia's parade was cancelled
   too.
2. **IRGC claims two tankers hit by mines in the Strait of Hormuz [CL]** —
   a supertanker carrying 2 million barrels; Brent rose to $93.8 (+0.9%).
3. **Trump tariffs: markets rebound [C]** — the new salvo looks milder
   than feared across 14 partners; STOXX +1.6%.

Every hero carries a WHY IT MATTERS in complete sentences. Every card and
every ALSO item carries a literal tag: **[C]** confirmed, **[R]** reported,
**[CL]** claim. Items about 25 Nov events carry **[CL]** plus the literal
text "25 Nov".

## Layout V153 (new in this loop)

Masthead, then the Macy's hero as one full-width banner (art left, text
right), then the Hormuz and tariff heroes side by side underneath it, then
10 cards in 2 rows of 5 with a mini-scene strip on top of each, then the
world map on the left with the ALSO list on the right, then the DATE CHECK
strip near the bottom, then a timeline strip, then the footer. Putting
DATE CHECK at the bottom instead of under the masthead is the clearest
break from every earlier variant in this loop (V1–V152).

The DATE CHECK names the seven stories that are *not* 26 November news
and were deliberately left out: COP31 failing on 22 Nov, Shenzhou-24
launching on 25 Nov, the Cairo tanker blast (31 dead, 25 Nov), the
Cartagena hostages freed on 25 Nov, the Australia–Solomon pact of 25 Nov,
the UK energy cap rising 26% on 25 Nov, and Huawei's conviction on 24 Nov.

## Files

- `entry.png` — the entry image, 1024x1024, rendered by `gen.py`. The
  image itself is the entry; `gen.py` is the program that drew it, and
  `main.py` is the program that ships it to the grader.
- `gen.py` — the renderer (Pillow, build time only). Every string is
  measured before it is drawn; the asserts at the end of `render()` fail
  the build instead of shipping clipped text, overlapping art, a pin in
  the sea, or a banned story in the wrong place.
- `main.py` — standard library only (os/shutil/hashlib/struct). Copies
  `entry.png` to `$MAKEFUN_OUTPUT_DIR/entry.png` after checking the PNG
  signature, the 1024x1024 canvas, and the 1 MiB cap.

## Verification

- `python3 gen.py` renders `entry.png` deterministically (same SHA-256
  across repeated runs) and runs asserts A0+A–J: the masthead title ink
  against every art box with no exception, text inside its parent box,
  no text over art, pins on land pixels, pin spacing, unique timeline
  labels, banned phrases absent from heroes/cards/ALSO (AWACS included),
  DATE CHECK holding exactly the seven excluded stories, single-mention
  rules (Ras Tanura 1x, Philadelphia 1x, no "Bangchak"), and a tag on
  every card and ALSO item.
- `entry.png`: 1024x1024, 199741 bytes,
  sha256 `0da36ee704383df909a509588a945ea3d5bf55f4e55fa2f852800a0073face72`.
- Revision V153r1 (27 Nov): the balloon-art clouds were drawn at absolute
  coordinates and covered three letters of the masthead title with white
  ovals; they are now offset by the art-box origin, asserted inside the
  art box, and the title is redrawn after all hero art, with a new assert
  (A0) checking the title ink against every art box with no exception.
  The ALSO item "NATO sends AWACS to watch Polish airspace" was removed
  (a 23 Nov decision, not 26 Nov news) and replaced by "Gold $3,572/oz,
  down 0.2% on Thursday [C]" (kanon Hero 3 market data: gold $3,572/oz,
  −0.2% Thursday). The masthead crop (2x) and ALSO crop (2x) were read
  back as images: the title reads "THE WORLD IN ONE DAY" in full and the
  gold item reads clearly; AWACS appears nowhere in the image.
- Stdlib-venv simulation: a clean venv without Pillow, run from a
  different working directory against a read-only copy of the repo, exits
  0 and produces a byte-identical `entry.png`. See the Verification
  section above for the exact digest the simulation must reproduce.

## Sources

Reuters, AP, BBC, CNN, Xinhua, NPR, UKMTO, ONS, FCC.
