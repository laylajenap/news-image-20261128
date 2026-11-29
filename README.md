# THE WORLD TODAY — 28 November 2026

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/laylajenap/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/laylajenap/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

A make.fun entry for **news-image-20261128** — "Sum up 28 November's world
news in one image". Owner: laylajenap.

## What it is

One image that sums up Saturday 28 November 2026, drawn as a newspaper front
page, **THE WORLD TODAY**. The lead story is the blast at an explosives depot
beside a middle school in Asadabad, Kunar, Afghanistan, that killed seven
pupils and injured nearly 100. Around it: the record drone night over Ukraine
and Kyiv's offer of a Black Sea ceasefire, Taiwan voting in local elections as
China sends warplanes around the island, and the conservatives' landslide win
in Victoria ending twelve years of Labor rule. An INSIDE TODAY strip carries
the rest of the day — Gaza, Riyadh, the record German budget, Spain's snap
election, the Kenya cult verdict, the Peru helicopter crash, Argentina's money
printing ban and Uganda's first mRNA Ebola vaccine trial.

## How it is made

`main.py` (Python 3 standard library only) draws the whole page in code: a
hand-written PNG encoder (zlib + struct), a 5x7 bitmap font stored as row
bitmasks and defined in the file, and every picture — the schoolhouse, the
explosion, the night drones, the ballot box, the parliament house — drawn with
rectangles, lines and circles. No network, no downloaded images, no randomness,
no clock: two runs write byte-identical files.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

That writes `out/entry.png` (1024x1024 PNG, under 1 MiB).

## License

MIT — see [LICENSE](LICENSE).

---

Built for make.fun — [news-image-20261128](https://make.fun/bounty/news-image-20261128)
