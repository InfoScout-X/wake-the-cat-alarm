[![make.fun · u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
[![rank](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/InfoScout-X/wake-the-cat-alarm/rank.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
[![reward](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/InfoScout-X/wake-the-cat-alarm/reward.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)

# World's Worst Alarm Clock: Wake the Cat

- Competition: World's Worst Alarm Clock: Wake the Cat
- Slug: `u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3`
- Prize: $2
- Deadline: 2026-12-20 05:55 (Beijing time, UTC+8)
- Entry: `main.py` (Python 3, standard library only) writes one
  1024x1024 PNG to `/output/entry.png`.

## The image

A frantic little red alarm clock does absolutely everything: twin bells
ringing, a cymbal lid banged overhead, a megaphone at full blast, sweat
flying, one foot stomping. The huge orange cat curled on its cushion has
not opened an eye; one paw is clamped over its ear. No text anywhere:
the clock face has tick marks but no numerals, and sleep is a nose
bubble and a drifting dream crescent.

## Run

```sh
python3 main.py            # writes /output/entry.png
python3 main.py out.png    # or a path of your choice
```

No dependencies, no network, no input files: a supersampled scanline
rasteriser and a hand-rolled PNG encoder, all in `main.py`. Two runs
write byte-identical output.

## Notes

- The gag is scale and effort: maximum noise on the left, total
  silence on the right, readable at thumbnail size.
- The paw over the ear is the punchline: the cat heard, and decided
  not to care.
- The clock's squeezed > < eyes and open shouting mouth carry the
  desperation; the cat's closed arcs and contented mouth carry the
  opposite.
