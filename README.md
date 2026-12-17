# He Tucked the Clock In — World's Worst Alarm Clock: Wake the Cat

[![make.fun](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3.svg)](https://make.fun/c/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
[![rank](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/oxrhein/alarm-clock-cat/rank.svg)](https://make.fun/c/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
[![reward](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/oxrhein/alarm-clock-cat/reward.svg)](https://make.fun/c/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)

An entry for the make.fun bounty
"World's Worst Alarm Clock: Wake the Cat":
https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3
(competition page:
https://make.fun/c/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)

## The picture

A huge orange tabby sleeps blissfully, curled around a tiny
twin-bell alarm clock. With one big paw the cat pulls a little
knitted blanket over the clock, tucking it into bed the way a
parent tucks in a child.

The clock is completely spent. Its eyes droop half closed, its
bells slump like tired ears, its small arms hang limp, its
ringing hammer lies dropped on the rug, and its mouth opens in
a small defeated yawn. It came to wake the cat; the cat put it
to sleep instead.

The joke needs no caption, so there is none: the image contains
no text, no letters, and no numerals anywhere. Even the clock
face carries only plain tick marks.

## How it runs

```sh
python3 main.py
```

The finished artwork ships in this repository as `clock.jpg`,
a 1024x1024 JPEG under the 1 MiB gate cap. The program reads
that file, validates it by walking its JPEG markers (start of
image, end of image, and the start-of-frame header that holds
the dimensions), and then copies the validated bytes unchanged
to `entry.png`.

The entry is written to `$MAKEFUN_OUTPUT_DIR/entry.png`, or to
`/output/entry.png` when that variable is not set. The output
folder is created if missing, but never deleted or emptied.

Only the Python standard library is used. There is no image
library dependency and no PIL import, so the entry runs the
same in the grading environment as it does here, and the bytes
the judge sees are exactly the picture in this repository.
