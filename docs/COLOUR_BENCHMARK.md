# What soil colour alone can say

**WP-LIB-6A. Run on 2026-12-26. A benchmark on other people's open data, not a GSIP estimator.**

GSIP hopes to learn from phone photos of soil. Before collecting any, it is fair to ask how much
colour could tell us if the camera were perfect. The
[Open Soil Spectral Library](https://docs.soilspectroscopy.org/) (OSSL) lets us ask: it holds
laboratory reflectance spectra and laboratory values for the same samples. We worked out the colour
each spectrum would have in standard daylight, then predicted the laboratory value from that colour.

**The colours here are simulated from prepared laboratory samples. No photograph was used.** Field
photos add moisture, texture, uneven light and camera processing, so they will usually do worse.

## Findings

1. **Colour carries some information about organic carbon.** In soil with at most
   12 % organic carbon it explains about 39 % of the variation on a log scale, or 28 to 30 % in plain
   percent carbon.
2. **Colour says little about clay or pH.** It explains about 11 % and 9 %, and the pH
   figure is on the lucky side: other random splits average 6 %.
3. **Beware the flattering number.** With peat and litter included, the United States score rises to
   0.76. Very dark, carbon-rich material is easy to tell apart; that is not skill on ordinary soil.
4. **What is learned in one collection only partly carries to another.** On the same soils the carbon score falls to 0.18 and 0.32. With organic soil included it can be worse than no prediction at all.
5. **The full spectrum does better than colour in every within-collection test, on the fitted scale.** That is the case
   for pairing photos with instruments.

This supports [SPEC §17.1 K1](SPEC.md#171-rules-added): no estimate from a photograph alone.

## Results within a collection

R² is 1 for a perfect prediction and 0 for always guessing the average. Error is the median absolute
error. The baseline always guesses the training median.

| Laboratory value              | Collection  | Samples | Colour R² | Full spectrum R² | Baseline error | Colour error | Spectrum error |
| ----------------------------- | ----------- | ------- | --------- | ---------------- | -------------- | ------------ | -------------- |
| Organic carbon, mineral soil  | KSSL (US)   | 14,137  | 0.39      | 0.76             | 0.60 %         | 0.45 %       | 0.27 %         |
| Organic carbon, mineral soil  | ICRAF-ISRIC | 3,674   | 0.39      | 0.64             | 0.33 %         | 0.27 %       | 0.23 %         |
| Organic carbon, all materials | KSSL (US)   | 19,747  | 0.76      | 0.94             | 1.36 %         | 0.89 %       | 0.63 %         |
| Organic carbon, all materials | ICRAF-ISRIC | 3,700   | 0.42      | 0.67             | 0.34 %         | 0.28 %       | 0.23 %         |
| Clay                          | ICRAF-ISRIC | 3,740   | 0.11      | 0.61             | 16.1 %         | 13.6 %       | 8.3 %          |
| pH in water                   | ICRAF-ISRIC | 3,776   | 0.09      | 0.53             | 1.00           | 0.85         | 0.61           |

Percentages are by weight. Carbon is fitted and scored for R² on a log scale; its errors are in
percent by weight. "Mineral soil" here means at most
12 % organic carbon by laboratory measurement. Someone holding a phone would not know that value, and
some surface litter layers fall under the cut.

The colour prediction comes with a 90 % interval. It held 85 to 87 % of the true values, so it is
slightly too narrow. For mineral soil in KSSL the typical interval was 3.3 percentage points of carbon
wide, against 6.2 for the baseline: useful, and still wide.

## How firm is the 39 %?

- **The cut matters.** For KSSL, R² is 0.32, 0.35, 0.39 and 0.47 with cuts at 5, 8, 12 and 20 % carbon. For
  ICRAF-ISRIC it is 0.32, 0.37, 0.39 and 0.40. The exact match at 12 % is partly coincidence.
- **Distance matters in KSSL.** Keeping larger areas together lowers its score: 0.39 with one-degree
  cells, 0.36 with five-degree and 0.32 with ten-degree. ICRAF-ISRIC stays at 0.39.
- **The scale matters.** In plain percent carbon the colour R² is 0.28 for KSSL and 0.30 for ICRAF-ISRIC.
  There the simple spectrum model makes a few very large errors on KSSL and scores below zero, although
  its median error is the smallest.

These extra checks average several random splits and are not part of the tool.

## Results between collections

| Organic carbon | Trained on  | Scored on   | Colour R² | Full spectrum R² | Values inside the colour interval |
| -------------- | ----------- | ----------- | --------- | ---------------- | --------------------------------- |
| Mineral soil   | ICRAF-ISRIC | KSSL        | 0.18      | 0.66             | 85 %                              |
| Mineral soil   | KSSL        | ICRAF-ISRIC | 0.32      | -0.33            | 82 %                              |
| All materials  | ICRAF-ISRIC | KSSL        | 0.13      | 0.83             | 65 %                              |
| All materials  | KSSL        | ICRAF-ISRIC | -2.54     | 0.19             | 76 %                              |

The spectrum also fails to carry over in one direction. Its model here is deliberately simple, and
the two collections were measured on different instruments.

## Method

- **Colour:** 380 to 730 nm in 10 nm steps, the CIE 1931 2-degree observer and D65, scaled so a perfect
  white is sRGB white, rounded to 8 bits, then converted with the pipeline's own `srgb_to_lab`.
- **Prediction from colour:** the median and 5th to 95th percentile of the 50 training samples with the
  most similar colours in CIELAB.
- **Prediction from the spectrum:** ridge regression on absorbance from 380 to 2450 nm.
- **Fair splits:** five folds by one-degree map cell (or county position, or site), so soil from one
  place is never on both sides. Collections are never mixed within a fold.
- **Outputs:** aggregate scores only. No location, sample identity, prediction or reusable model is
  written.

No settings were tuned. A separate check with gradient-boosted trees, split by site instead of map
cell, gave 0.79 (KSSL) and 0.41 (ICRAF-ISRIC) for carbon in all materials, 0.11 for clay and 0.18
for pH, so pH may hold slightly more than the table shows. That check is not in this repository.

## Data and licences

- Only rows whose sample and scan are both marked CC-BY are read: 23,647 samples from the
  Kellogg Soil Survey Laboratory (KSSL; its scans here come from the USDA Rapid Carbon Assessment)
  and the ICRAF-ISRIC library. The 40,764 LUCAS rows carry a JRC
  licence agreement and are refused.
- The files are not copied into this repository. Clay and pH are scored on ICRAF-ISRIC only, because too
  few KSSL rows in these files have them.
- These collections over-represent some places and are not a sample of the world's soils.

Please cite Safanelli and others (2025), _Open Soil Spectral Library (OSSL): Building reproducible soil
calibration models through open development and community engagement_, PLOS ONE 20(1): e0296545,
<https://doi.org/10.1371/journal.pone.0296545>. GSIP is independent of OSSL, and these results are ours,
not theirs.

## Run it

About 200 MB of downloads. No account or new dependency is needed.

```sh
base=https://storage.googleapis.com/soilspec4gg-public
for name in ossl_visnir_L0_v1.2 ossl_soillab_L1_v1.2 ossl_soilsite_L0_v1.2; do
  curl -O "$base/$name.csv.gz"
done
uv run python -m ml.open_spectra_benchmark \
  --spectra ossl_visnir_L0_v1.2.csv.gz \
  --laboratory ossl_soillab_L1_v1.2.csv.gz \
  --sites ossl_soilsite_L0_v1.2.csv.gz \
  --output colour-benchmark.json
```

Keep the downloads outside the repository. The results above came from these files (SHA-256):

- spectra `e5a08c0deda182b7c123505c9f39adf9f5c9f6313c0022e74c51bc1f10b27a83`
- laboratory `29554a5aab85e942373885d1f300c84caa94e7888ee28f0f44a6d9cc7bce80d9`
- sites `7dffacfbbce8f1d77b5f76f33b2182e963bb846bcd8e56a0df1fa0dc6974b6b2`
