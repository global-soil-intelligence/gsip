# First bench test: 44 photos

**Status: ready to run (WP-COLLECT-7). No real photo has been scored yet.** This is a smaller start
on the [validation plan](validation-plan.md). It asks one question: when two phones photograph the
same soil, does the printed card bring their colours together?

It says nothing about carbon, clay or any other soil property. A phone photo is an RGB observation,
not a spectrum.

## What you need

- 2 different phones, ideally one iPhone and one Android
- The [A6 colour card](https://globalsoilintelligence.com/card/), printed at 100 % on matte paper. The
  20 mm line must measure 20 mm.
- 3 dry soils that look different, crumbled and level in a tray about 10 cm wide
- A plain table, open shade, a spot in direct sun, and one lamp
- A 30 cm stick to set the distance

You do not need a commercial colour card.

## Set up

1. **Cut the card out** along its edge. It is A6 (105 × 148 mm) and prints on a larger sheet.
2. Lay the card flat with its writing upright. Put the tray **to the right of the card, 25 mm away,
   level with the card's middle**. Raise the card so it is level with the soil.
3. On each phone, turn off the flash and filters, and HDR if the phone lets you. Stay on the 1× lens and
   the ordinary resolution, not 48, 50 or 108 megapixels.
4. Set each phone to save JPEG. On an iPhone: Settings, Camera, Formats, Most Compatible.
5. Leave white balance and exposure on automatic. That is how most people will use their phones. The
   [standard procedure](capture-protocol.md) locks both, and the report will say this set did not. If
   your camera app can lock them, do so on both phones and add `--camera locked` to the first command.
6. Keep people, papers and anything private out of the frame.

**Try one photo first.** Problems are easiest to fix before all 44. Check that card and tray are whole,
sharp and in the same light.

## Take the photos

Hold the phone flat above the table, 30 cm up, with the whole card and tray in view. For **each
phone**, take these 22 photos in this order. Lift the phone away between photos.

| Photos | Where       | What                            |
| ------ | ----------- | ------------------------------- |
| 3      | Direct sun  | Soil 1                          |
| 9      | Open shade  | Soil 1, 2, 3: 3 photos each     |
| 9      | Indoor lamp | Soil 1, 2, 3: 3 photos each     |
| 1      | Indoor lamp | Soil 1 with the card taken away |

Delete any extra shots so that each phone has exactly 22. Do not edit or crop them.

## Score them

You need a copy of this repository and [uv](https://docs.astral.sh/uv/getting-started/installation/).
Keep the photos somewhere else. From the repository:

```sh
uv run python -m pipeline.bench_test plan ~/gsip-bench
```

That makes the folders `phone-1` and `phone-2` in `~/gsip-bench`. Put each phone's 22 photos in its
folder, as they came off the phone. Then:

```sh
uv run python -m pipeline.bench_test collect ~/gsip-bench
uv run python -m pipeline.bench_test score ~/gsip-bench
```

Open the `previews` folder. **The red square must sit on soil in every photo.** If it does not, the
tray was in the wrong place and that photo's soil colour means nothing.

Then read `report.md`. Lower numbers are better, and "after" should be well below "before". Share only
`report.md` and `report.json`. The photos, previews and other files stay private.

## How far to trust the result

- Two phones and three soils are a first look, not proof. The report says "not enough data" when a
  score has fewer than three groups behind it, or when too many photos could not be used.
- The targets were written in the validation plan before any photo was taken. A "not met" is a real
  answer and should be published like any other.
- The tool has been rehearsed on drawn photos only. Real ones may show problems the rehearsal could not.
