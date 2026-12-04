# The World in One Day — Friday 4 December 2026

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/VGODleader/news-image-20261204-entry/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/VGODleader/news-image-20261204-entry/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

A one-page broadsheet that sums up the world news of **Friday 4 December
2026** in a single 1024×1024 image: 25 stories from more than 20 countries
across 5 continents.

- **Three drawn leads** — a Russian missile hits a Kyiv shopping centre;
  Nvidia's Jensen Huang tells the Senate some chips were smuggled to China;
  the strongest El Niño on record peaks.
- **Four pictured cards** — tankers hit mines in Hormuz, Bitcoin slides
  toward $50,000, Warren Buffett dies at 96, and a swimming world record
  falls in Beijing.
- **An 18-item numbered wire**, a **BY THE NUMBERS** strip, region chips,
  and a **DATE CHECK** box that quarantines two stories reported on
  4 December that actually happened on 3 December.

## How it works

`main.py` is pure Python 3 standard library. It paints the page on its own
pixel canvas with a small hand-drawn 5×7 bitmap typeface defined in the
file, draws every picture from shapes (no photographs), and writes the
result with a minimal PNG encoder. No network, no clock, no randomness —
two runs produce byte-identical output.

## Run it

```sh
python3 main.py            # writes /output/entry.png
MAKEFUN_OUTPUT_DIR=out python3 main.py   # or a local folder
```

Every story was checked against named news sources dated 4 December 2026;
see `SOURCES.md`.
