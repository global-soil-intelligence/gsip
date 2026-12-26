# Two soils side by side: which looks richer in carbon?

**WP-LIB-6B. Run on 2026-12-26. Research code, not connected to any app, service or public output.**

The design target is a farmer with one phone and nothing else: no card, no printer, no second phone.
So the comparison engine asks a smaller question than "how much carbon?". Put two **dry** soils side by
side in the same light, take one photo, and it says which looks richer in organic carbon, or "too close
to call".

It uses one rule: the clearly darker soil is probably the richer one. "Clearly" means at least 10 units
of CIE L\* (0 is black, 100 is white). The code is
[`pipeline/compare_soils.py`](../pipeline/compare_soils.py).

## The test

We tested it on real phone photos with laboratory carbon values: 84 dried soils from Maranhão, Brazil,
each photographed in a dish on white paper with four phones. They are open data by Azevedo, Costa, Sousa,
Silva and Morais ([Zenodo 22876123](https://doi.org/10.5281/zenodo.22876123), CC BY 4.0). We made no
change to their photos beyond cutting out the soil and paper and, where stated, matching exposure. No
photo or laboratory value is copied into this repository.

The rule and the 10-unit cut-off were fixed before any of these photos was scored. The cut-off came from
an exploratory check on simulated colours of other soils (from the same open spectra as
[COLOUR_BENCHMARK.md](COLOUR_BENCHMARK.md)); that check is not in the repository. Nothing was fitted to
these photos.

## Results

Every possible pair of the 84 soils, 3,485 per phone. Guessing would be right half the time.

| Phone | Right when it answered | 95 % range | Gave an answer | Photos exactly as taken |
| ----- | ---------------------- | ---------- | -------------- | ----------------------- |
| 1     | 93 %                   | 86 to 98 % | 36 %           | 94 %                    |
| 2     | 94 %                   | 88 to 98 % | 26 %           | 94 %                    |
| 3     | 92 %                   | 86 to 97 % | 44 %           | 92 %                    |
| 4     | 93 %                   | 86 to 97 % | 31 %           | 90 %                    |

The ranges redraw whole soils, because pairs share soils. On most pairs the engine declines to answer.

**It is best when the difference is large.** Share right, with the share of pairs answered in brackets:

| Richer soil has           | Phone 1     | Phone 2     | Phone 3      | Phone 4     |
| ------------------------- | ----------- | ----------- | ------------ | ----------- |
| 1 to 1.5 times the carbon | 79 % (18 %) | 74 % (12 %) | 76 % (24 %)  | 74 % (15 %) |
| 1.5 to 2 times            | 91 % (32 %) | 93 % (22 %) | 92 % (41 %)  | 93 % (28 %) |
| 2 to 3 times              | 97 % (44 %) | 99 % (26 %) | 97 % (57 %)  | 97 % (37 %) |
| over 3 times              | 99 % (68 %) | 99 % (58 %) | 100 % (74 %) | 99 % (62 %) |

Pairs from the same place did as well as pairs from different places, but 43 of the 84 soils come from
one place, going by their sample codes.

## Use one phone and one photo

Comparing a photo from one phone with a photo from another is worse, and can rank a soil against itself:

| Phones  | Right, exposure matched | Right, as taken | Same soil wrongly ranked, matched | Same soil wrongly ranked, as taken |
| ------- | ----------------------- | --------------- | --------------------------------- | ---------------------------------- |
| 1 and 2 | 93 %                    | 94 %            | 0 of 84                           | 8 of 84                            |
| 1 and 3 | 87 %                    | 90 %            | 0 of 84                           | 0 of 84                            |
| 1 and 4 | 90 %                    | 89 %            | 1 of 84                           | 1 of 84                            |
| 2 and 3 | 89 %                    | 78 %            | 0 of 84                           | 29 of 84                           |
| 2 and 4 | 89 %                    | 74 %            | 1 of 84                           | 24 of 84                           |
| 3 and 4 | 93 %                    | 91 %            | 0 of 84                           | 0 of 84                            |

## What this does not show

- **No photo here held two soils.** Each pair is two photos. The main score uses the white paper to match
  their exposures, standing in for one photo. The "as taken" score skips that step.
- **These soils were prepared, dry and laid out in dishes.** Clods, stubble, stones, shadows and field
  light are untested. So are soils from anywhere else.
- **Damp soil will fool it.** Water darkens soil. When we darkened one copy of each soil to half its light, the
  engine wrongly called the darker copy richer for 33 to 80 % of soils, depending on the phone. A photo cannot
  show that a soil is dry, so the engine refuses unless the person says both are.
- **Dark minerals can fool it too.** Colour is not carbon. Compare soils of a similar kind.
- **It cannot measure change over time, an amount, or anything to be paid for.**

## What it may be used for

Under [SPEC §17.1 K1](SPEC.md#171-rules-added) no estimate may rest on a photograph alone. This result does not
change that rule. Offering the comparison to the public needs Justin's decision and a reviewed amendment.

## Run it again

Download the record, unzip each `images_deviceN.zip` into `photos/deviceN/` without subfolders, and
unzip `soc_data_and_analysis_code.zip`. Then:

```sh
uv run python -m ml.phone_pair_benchmark --images photos \
  --index soc_data_code/data/image_index.csv \
  --reference soc_data_code/data/soc_reference.csv --output report.json
```

Every photo is checked against its published hash. The report holds totals only.
