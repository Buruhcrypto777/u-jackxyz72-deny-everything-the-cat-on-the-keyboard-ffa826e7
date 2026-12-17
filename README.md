# Deny Everything: The Cat on the Keyboard

One frame, one culprit. An orange tabby has been caught sitting squarely
on the keyboard: one paw is raised in a flat-palmed "wasn't me," the other
is still planted on the red ENTER key, and the monitor behind it shows
exactly what that paw just did — a polite "DEAR BOSS," followed by a long
smear of home-row gibberish, a paw print, and a red SENT! stamp. The cat's
eyes have slid as far from the guilty paw as anatomy allows.

The picture is drawn from scratch by `main.py` using only the Python
standard library: a small scanline rasterizer (ellipses, polygons, thick
lines, a 5x7 bitmap font) renders the scene at twice the final size, then
box-downsamples it to a smooth 1024x1024 PNG and encodes it with `zlib`.
No image assets, no randomness, no network — every run produces the exact
same bytes.

Run it with:

```sh
python3 -P -s main.py
```

It writes `entry.png` into `$OUTPUT_DIR` when that variable is set, and
into `/output` otherwise.

[![make.fun badge](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7.svg)](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7.svg)
[![rank](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/Buruhcrypto777/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/rank.svg)](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/Buruhcrypto777/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/rank.svg)
[![reward](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/Buruhcrypto777/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/reward.svg)](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/Buruhcrypto777/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/reward.svg)
