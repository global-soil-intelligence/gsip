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

We tested it on real phone photos with laboratory carbon values: 84 soils from Maranhão, Brazil, each
photographed in a dish on white paper with four phones. The dataset is "Data and code supporting 'Robust
evaluation of smartphone-based digital soil imaging for soil organic carbon estimation across multiple
devices'" by Azevedo, Costa, Sousa, Silva and Morais
([Zenodo 22876123](https://doi.org/10.5281/zenodo.22876123)), under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). To score the photos we shrank them, cut out the
soil and paper and, where stated, matched exposure. No photo or laboratory value is copied into this repository.

The 10-unit cut-off came from an exploratory check on simulated colours of other soils, from the same open
spectra as [COLOUR_BENCHMARK.md](COLOUR_BENCHMARK.md). That check is not in the repository. We chose the
cut-off before scoring these photos, then scored other cut-offs too and kept it. The code that finds the
dish was built on these photos.

## Results

Every pair of soils with different carbon values: 3,485 pairs per phone. Guessing would be right half the time.

| Phone | Right when it answered | 95 % range | Gave an answer | As taken: right | As taken: answered |
| ----- | ---------------------- | ---------- | -------------- | --------------- | ------------------ |
| 1     | 93 %                   | 86 to 98 % | 36 %           | 94 %            | 35 %               |
| 2     | 93 %                   | 88 to 98 % | 26 %           | 94 %            | 19 %               |
| 3     | 92 %                   | 86 to 97 % | 44 %           | 92 %            | 43 %               |
| 4     | 93 %                   | 87 to 97 % | 31 %           | 90 %            | 33 %               |

The ranges redraw whole soils, because pairs share soils. The four phones are **not four separate tests**:
they photographed the same 84 soils, and the same few soils cause many of the errors.

**Most of the skill comes from declining.** Made to answer every pair, the same rule is right 77 to 79 % of
the time. The table gives the share right, with the share of pairs answered in brackets:

| Lightness gap needed | Phone 1          | Phone 2          | Phone 3      | Phone 4          |
| -------------------- | ---------------- | ---------------- | ------------ | ---------------- |
| none, always answer  | 78 % (over 99 %) | 78 % (over 99 %) | 79 % (100 %) | 77 % (over 99 %) |
| 3                    | 85 % (77 %)      | 85 % (72 %)      | 84 % (81 %)  | 83 % (76 %)      |
| 6                    | 89 % (58 %)      | 89 % (48 %)      | 88 % (65 %)  | 88 % (55 %)      |
| 10 (the engine)      | 93 % (36 %)      | 93 % (26 %)      | 92 % (44 %)  | 93 % (31 %)      |
| 15                   | 96 % (19 %)      | 96 % (11 %)      | 96 % (24 %)  | 96 % (14 %)      |

**It is weakest when the two soils are close.** Share right when it answered, with the 95 % range:

| Richer soil has           | Phone 1            | Phone 2            | Phone 3                 | Phone 4            |
| ------------------------- | ------------------ | ------------------ | ----------------------- | ------------------ |
| 1 to 1.5 times the carbon | 79 % (68 to 92 %)  | 74 % (60 to 90 %)  | 76 % (66 to 88 %)       | 74 % (61 to 88 %)  |
| 1.5 to 2 times            | 91 % (77 to 99 %)  | 93 % (82 to 100 %) | 92 % (80 to 99 %)       | 93 % (81 to 99 %)  |
| 2 to 3 times              | 97 % (88 to 100 %) | 99 % (96 to 100 %) | 97 % (88 to 100 %)      | 97 % (92 to 100 %) |
| 3 times or more           | 99 % (97 to 100 %) | 99 % (96 to 100 %) | over 99 % (98 to 100 %) | 99 % (96 to 100 %) |

Pairs from different places did about as well as pairs from the same place. By their sample codes, 43 of the 84
soils come from one place.

## Use one phone and one photo

Comparing a photo from one phone with a photo from another is usually worse, and can rank a soil against itself:

| Phones  | Right, matched    | Right, as taken   | Same soil ranked, matched | Same soil ranked, as taken |
| ------- | ----------------- | ----------------- | ------------------------- | -------------------------- |
| 1 and 2 | 93 % (86 to 98 %) | 93 % (88 to 97 %) | 0 of 84                   | 8 of 84                    |
| 1 and 3 | 87 % (79 to 94 %) | 90 % (82 to 96 %) | 0 of 84                   | 0 of 84                    |
| 1 and 4 | 90 % (81 to 96 %) | 89 % (80 to 95 %) | 1 of 84                   | 1 of 84                    |
| 2 and 3 | 89 % (81 to 95 %) | 78 % (68 to 86 %) | 0 of 84                   | 29 of 84                   |
| 2 and 4 | 89 % (81 to 95 %) | 74 % (64 to 83 %) | 1 of 84                   | 24 of 84                   |
| 3 and 4 | 93 % (87 to 98 %) | 91 % (85 to 97 %) | 0 of 84                   | 0 of 84                    |

## Damp soil will fool it

Water darkens soil, and a photo cannot show that a soil is dry. So the engine refuses unless the person says
both soils are. No photo of damp soil was tested. As a rough simulation we darkened one copy of each soil and
compared it with itself. The engine wrongly called the darker copy richer for:

| Light kept by the darker copy | Phone 1  | Phone 2  | Phone 3  | Phone 4  |
| ----------------------------- | -------- | -------- | -------- | -------- |
| 80 %                          | 0 of 84  | 0 of 84  | 0 of 84  | 0 of 84  |
| 70 %                          | 0 of 84  | 0 of 84  | 0 of 84  | 0 of 84  |
| 60 %                          | 9 of 84  | 1 of 84  | 9 of 84  | 7 of 84  |
| 50 %                          | 58 of 84 | 28 of 84 | 64 of 84 | 67 of 84 |

## What this does not show

- **No photo here held two soils.** Each pair is two photos. The main score uses the white paper to match their
  exposures, standing in for one photo. "As taken" skips that step.
- **These soils were prepared and laid out in dishes.** Clods, stubble, stones, shadows and field light are
  untested. So are soils from anywhere else.
- **Rejected photos were not published.** The dataset holds only the photos its authors accepted, one per soil
  and phone, so we could not test how steady repeat photos are.
- **Dark minerals can fool it.** Colour is not carbon. Compare soils of a similar kind.
- **It cannot measure change over time, an amount, or anything to be paid for.**

## What it may be used for

[SPEC §19](SPEC.md#19-side-by-side-comparison-on-the-phone-v20) allows one use: a person compares two dry soils on
their own phone and is told which looks richer, or that it is too close to call. No amount, no upload, no record.
Everything else stays under [K1](SPEC.md#171-rules-added): no estimate from a photograph alone.

## Run it again

Download the record, unzip each `images_deviceN.zip` into `photos/deviceN/` without subfolders, and
unzip `soc_data_and_analysis_code.zip`. Then:

```sh
uv run python -m ml.phone_pair_benchmark --images photos \
  --index soc_data_code/data/image_index.csv \
  --reference soc_data_code/data/soc_reference.csv --output report.json
```

Every photo is checked against its published hash. The report holds totals only.
