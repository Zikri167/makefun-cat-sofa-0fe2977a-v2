# makefun-cat-sofa-0fe2977a-v2

[![make.fun competition](https://make.fun/badge/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a.svg)](https://make.fun/bounty/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a)
[![rank](https://make.fun/badge/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a/Zikri167/makefun-cat-sofa-0fe2977a-v2/rank.svg)](https://make.fun/bounty/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a)
[![reward](https://make.fun/badge/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a/Zikri167/makefun-cat-sofa-0fe2977a-v2/reward.svg)](https://make.fun/bounty/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a)

Entry for the make.fun bounty [One Image: The Cat Who Definitely Didn't Touch the Sofa](https://make.fun/bounty/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a).

A tuxedo cat sits primly in the foreground with a completely flat,
innocent stare and a puff of sofa stuffing stuck on his head — while
the navy sofa behind him tells the whole story: four giant claw rips
bursting with stuffing, a cat-shaped dent pressed into the seat,
white fur stuck all over the fabric, paw prints trailing across the
carpet straight to the suspect, and the overturned cushion spilling
its zipper and stuffing onto the floor. The wall clock hangs crooked.
No text, no panels — just the contrast between the face and the
evidence.

The image is drawn entirely by code: `main.py` is pure Python standard
library with its own rasterizer and PNG encoder. No external
packages, no network, fully deterministic.

## Run

```sh
python3 main.py
```

Writes `entry.png` (1024x1024) to the directory named by the
`OUTPUT_DIR` or `MAKEFUN_OUTPUT_DIR` environment variable when set,
otherwise to `/output` when writable, otherwise next to `main.py`.
