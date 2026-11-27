# News image: Friday, 27 November 2026

[![Competition](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/c/news-image-20261127)
[![Rank](https://make.fun/badge/news-image-20261127/Krwanz/news-image-20261127/rank.svg)](https://make.fun/c/news-image-20261127)
[![Reward](https://make.fun/badge/news-image-20261127/Krwanz/news-image-20261127/reward.svg)](https://make.fun/c/news-image-20261127)

Entry for the [news-image-20261127 bounty on make.fun](https://make.fun/c/news-image-20261127): one image that sums up the world news of **Friday, 27 November 2026**.

![The front page](entry.png)

## The day's news

- **Lead story — Drone strike in Kuwait kills two Italians.** An Iranian drone hit an air-defence site in Kuwait, killing two Italian workers. Tehran denies responsibility as Gulf tensions rise. (New York Times, BBC, NDTV)
- **Middle East — Israeli strikes kill 10 in Gaza.** Hamas weighs its response after the deadliest day for the fragile ceasefire. (Reuters)
- **Europe — UK migration at lowest since 1997.** Net migration fell to its lowest level in nearly 30 years, new figures show. (New York Times)
- **United States — Storm halts Macy's Parade.** The 100th Thanksgiving Day Parade is postponed for the first time as a huge storm sweeps the East Coast; over 500,000 homes lose power. (Newstalk ZB)
- **Mediterranean — Tanker capsizes off Ibiza.** A diesel tanker carrying up to 7,000 tonnes capsizes near Ibiza; one crew member is dead and a spill is feared. (BBC)
- **Sport — Chess: Gukesh holds Sindarov.** Game 3 of the World Championship ends in a marathon draw; nothing separates the champion and his challenger after three games. (India Today, The Hindu)

## How it works

`main.py` is pure Python 3.13 standard library. It draws the front page with a hand-written PNG encoder (zlib + struct) and a built-in 5×7 bitmap font — no external packages, no network — and writes it to `/output/entry.png`. The output is fully deterministic: run it twice and the bytes are identical.

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Output: one PNG, 1024×1024 pixels, under 1 MiB.
