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

1. Lay the card flat with its writing upright. Put the tray **to the right of the card, 25 mm away,
   level with the card's middle**. Raise the card so it is level with the soil.
2. On each phone, turn off the flash, HDR and filters, and stay on the 1× lens.
3. Set each phone to save JPEG. On an iPhone: Settings, Camera, Formats, Most Compatible.
4. Keep people, papers and anything private out of the frame.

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

From the repository, with the folder kept somewhere else:

```sh
uv run python -m pipeline.bench_test plan ~/gsip-bench
```

Put each phone's photos in `~/gsip-bench/phone-1` and `~/gsip-bench/phone-2`, with their original
names. Then:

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
  score has fewer than three groups behind it.
- The targets were written in the validation plan before any photo was taken. A "not met" is a real
  answer and should be published like any other.
- The tool has been rehearsed on drawn photos only. Real ones may show problems the rehearsal could not.
