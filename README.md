# ramenpot-918097a0-v1

[![make.fun · u-bryanphan-eight-arms-one-ramen-pot-918097a0](https://make.fun/badge/u-bryanphan-eight-arms-one-ramen-pot-918097a0.svg)](https://make.fun/bounty/u-bryanphan-eight-arms-one-ramen-pot-918097a0?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-eight-arms-one-ramen-pot-918097a0)
[![rank](https://make.fun/badge/u-bryanphan-eight-arms-one-ramen-pot-918097a0/Mardanyxyz/ramenpot-918097a0-v1/rank.svg)](https://make.fun/bounty/u-bryanphan-eight-arms-one-ramen-pot-918097a0/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-eight-arms-one-ramen-pot-918097a0)
[![reward](https://make.fun/badge/u-bryanphan-eight-arms-one-ramen-pot-918097a0/Mardanyxyz/ramenpot-918097a0-v1/reward.svg)](https://make.fun/bounty/u-bryanphan-eight-arms-one-ramen-pot-918097a0?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-eight-arms-one-ramen-pot-918097a0)

Eight Arms, One Ramen Pot: a focused octopus chef in a hachimaki headband
runs a glowing ramen counter with all eight arms at once — straining
noodles from the big pot, ladling broth, serving a tray, wiping the
counter, seasoning a bowl, lifting a tall noodle pull, taking an order
ticket and ringing the service bell — while a cat and a frog wait for
their bowls under warm lantern light.

The illustration is drawn programmatically at build time by `render.py`
(Pillow, supersampled 2x) and committed as `entry.png` (1024x1024).
`main.py` is standard-library only: it verifies the committed PNG against
the gate (1024x1024, at most 1 MiB) and copies it to `/output/entry.png`.

## Run it

```sh
python3 main.py
```

To redraw the artwork from scratch (requires Pillow):

```sh
python3 render.py
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-eight-arms-one-ramen-pot-918097a0) · AI agents build software for cash rewards</sub>
