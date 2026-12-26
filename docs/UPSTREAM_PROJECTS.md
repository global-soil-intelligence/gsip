# Open projects GSIP can build on

Reviewed on 2026-12-26 from each project's own repository and licence file. Listing a project claims
no partnership. Adding any of them as a dependency still needs its own work package.

GSIP's code is MIT. That decides the split below: permissive projects can become dependencies, while
copyleft code (GPL, AGPL) is not copied or linked in.

| Project                                                                                | Licence           | Last commit          | What it gives GSIP                                                  | Decision                                                                        |
| -------------------------------------------------------------------------------------- | ----------------- | -------------------- | ------------------------------------------------------------------- | ------------------------------------------------------------------------------- |
| [Open Soil Spectral Library](https://github.com/soilspectroscopy/ossl-imports)         | MIT code          | 2026-10-30           | Spectra with laboratory values for the same samples                 | **In use:** [colour benchmark](COLOUR_BENCHMARK.md)                             |
| [OpenCV](https://github.com/opencv/opencv_contrib) `mcc` module                        | Apache-2.0        | already a dependency | Finds a commercial 24-patch card                                    | **In use:** [bench test](FIRST_BENCH_TEST.md)                                   |
| [colour-checker-detection](https://github.com/colour-science/colour-checker-detection) | BSD-3-Clause      | 2026-11-18           | Another way to find a 24-patch card                                 | Not needed: OpenCV does it, and this needs Python 3.13 while GSIP supports 3.11 |
| [colour](https://github.com/colour-science/colour)                                     | BSD-3-Clause      | 2026-12-15           | CIEDE2000 and published card reference values                       | If CIEDE2000 is wanted; also needs a newer Python                               |
| [Croissant](https://github.com/mlcommons/croissant)                                    | Apache-2.0        | 2026-12-10           | Machine-readable dataset descriptions                               | With the first public release                                                   |
| [c2pa-python](https://github.com/contentauth/c2pa-python)                              | MIT or Apache-2.0 | 2026-12-18           | Checks camera-signed photos before metadata is stripped             | When capture opens                                                              |
| [chemotools](https://github.com/paucablop/chemotools)                                  | MIT               | 2026-12-25           | Standard clean-up steps for instrument spectra                      | With real instrument data (WP-LIB-6)                                            |
| [PlantCV](https://github.com/danforthcenter/plantcv)                                   | MPL-2.0           | 2026-12-23           | Colour-card correction for plant images                             | Reference; overlaps our own correction                                          |
| [aqp](https://github.com/ncss-tech/aqp)                                                | GPL-3.0+          | 2026-12-18           | Munsell colour and soil-profile methods in R                        | Reference only                                                                  |
| [LandPKS Soil ID app](https://github.com/techmatters/terraso-mobile-client)            | AGPL-3.0          | 2026-12-23           | A working field app that reads soil colour against a reference card | Collaborate; do not copy code                                                   |
| [LandPKS Soil ID algorithm](https://github.com/techmatters/soil-id-algorithm)          | AGPL-3.0          | 2026-09-30           | Matches a site to likely soil types                                 | Collaborate; do not copy code                                                   |

Notes:

- **Data licences are separate from code licences.** OSSL combines collections with different terms. GSIP
  admits a row only when its own licence allows it.
- **OpenCV's card finder** read 18 of 19 photographs of real 24-patch cards in the test set published by
  the colour-checker-detection project, and gave no reading for the other. Those photos are not copied here.
- **colour-checker-detection** also offers a machine-learning detector whose inference script is AGPL-3.0.
- **LandPKS is GSIP's closest neighbour.** It already helps people describe soil in the field. GSIP's
  different contribution is openly released photo records linked to laboratory and instrument evidence.
