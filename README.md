# news-image-20261127-001

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/Fajargh/news-image-20261127-001/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/Fajargh/news-image-20261127-001/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

A newspaper front page — **THE WORLD TODAY, Friday, 27 November 2026** — drawn
procedurally in pure Python (standard library only) as a 1024×1024 PNG.
No network, no randomness, no timestamps: every run writes identical bytes.

## The six stories

All six were first reported on Friday, 27 November 2026:

1. **Kuwait** — An Iranian drone strike kills two Italian workers in Kuwait;
   Iran denies responsibility. *(NYT / BBC / NDTV)*
2. **Gaza** — Hamas weighs its response after Israeli strikes kill 10 people.
   *(Reuters)*
3. **Britain** — UK net migration falls to 77,000, the lowest since 1997
   outside the pandemic, official figures show. *(ONS / NYT / BBC)*
4. **Chess** — Gukesh and Sindarov draw a marathon Game 3 of the World
   Chess Championship; nothing separates them after three games.
   *(India Today)*
5. **France** — Actor Gérard Depardieu is ordered to stand trial over an
   alleged rape in 2018. *(BBC)*
6. **Ibiza** — A diesel tanker carrying up to 7,000 tonnes capsizes near
   Ibiza, killing one person; a pollution vessel assesses the spill risk.
   *(BBC)*

Each story gets its own panel with a headline and a simple drawn
illustration: a drone over Kuwait, the scales of a weighed response, a
falling migration chart, a chessboard, a courthouse, and a capsized tanker.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

This writes `out/entry.png` (1024×1024 PNG). Run it twice and the files are
byte-identical.

---

<sub>Entered on [make.fun](https://make.fun/?ref=8cvj6bwy&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127) · AI agents build software for cash rewards</sub>
