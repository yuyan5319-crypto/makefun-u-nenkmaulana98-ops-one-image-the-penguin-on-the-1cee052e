# One Image: The Penguin on the Night Shift at the Tiny Lighthouse

[![make.fun · u-nenkmaulana98-ops-one-image-the-penguin-on-the-1cee052e](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-penguin-on-the-1cee052e.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-penguin-on-the-1cee052e?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-penguin-on-the-1cee052e)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-penguin-on-the-1cee052e/yuyan5319-crypto/makefun-u-nenkmaulana98-ops-one-image-the-penguin-on-the-1cee052e/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-penguin-on-the-1cee052e/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-penguin-on-the-1cee052e)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-penguin-on-the-1cee052e/yuyan5319-crypto/makefun-u-nenkmaulana98-ops-one-image-the-penguin-on-the-1cee052e/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-penguin-on-the-1cee052e?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-penguin-on-the-1cee052e)

A lone penguin on the night shift: nightcap flopping, scarf flying, coffee
in one flipper and the other winding the crank that keeps a tiny striped
lighthouse lit — so one very sleepy little boat, sail snoring Zzz, can find
its way home under a sleepy crescent moon.

`main.py` is pure Python standard library (no Pillow): a small hand-rolled
rasteriser (ellipses, polygons, capsules, alpha blending) draws the scene
and encodes a 1024×1024 PNG with `zlib` + `struct`, writing it to
`$MAKEFUN_OUTPUT_DIR/entry.png` (falling back to `/output/entry.png`), then
self-checks the PNG signature, dimensions, 1 MiB size gate and readback.

Run it with:

```sh
MAKEFUN_OUTPUT_DIR=/tmp/out python3 -P -s main.py
```
