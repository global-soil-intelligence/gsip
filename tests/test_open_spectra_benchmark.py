"""WP-LIB-6A. Every spectrum, place and laboratory value here is invented."""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import numpy as np
import pytest

from ml import open_spectra_benchmark as bench

SPECTRA = ["id.layer_uuid_txt", "dataset.code_ascii_txt", "scan.visnir.license.title_ascii_txt"]
SITES = [
    "id.layer_uuid_txt",
    "dataset.license.title_ascii_txt",
    "latitude.point_wgs84_dd",
    "longitude.point_wgs84_dd",
    "latitude.county_wgs84_dd",
    "longitude.county_wgs84_dd",
    "id.dataset.site_ascii_txt",
]


def curve(level: float) -> list[float]:
    return [round(level * (0.5 + 0.5 * i / 207), 5) for i in range(len(bench.WAVELENGTHS))]


def write(path: Path, header: list[str], rows: list[list[object]]) -> Path:
    with path.open("w", newline="") as output:
        csv.writer(output).writerows([header, *rows])
    return path


def files(
    root: Path, count: int = 4, *, scan: str = "CC-BY", site: str = "CC-BY"
) -> tuple[Path, Path, Path]:
    generator = np.random.default_rng(7)
    spectra, lab, sites = [], [], []
    for i in range(count):
        level = 0.1 + 0.6 * float(generator.random())
        carbon = 8 * (0.75 - level) + 0.1
        spectra.append([f"s{i}", "SYNTHETIC", scan, *curve(level)])
        lab.append([f"s{i}", carbon, float(generator.random()) * 60, "NA"])
        sites.append([f"s{i}", site, 10 + i % 60 + 0.123, 20.456, "NA", "NA", f"p{i}"])
    lab_header = [
        "id.layer_uuid_txt",
        "oc_usda.c729_w.pct",
        "clay.tot_usda.a334_w.pct",
        "ph.h2o_usda.a268_index",
    ]
    return (
        write(
            root / "spectra.csv",
            [*SPECTRA, *(f"scan_visnir.{nm}_ref" for nm in bench.WAVELENGTHS)],
            spectra,
        ),
        write(root / "lab.csv", lab_header, lab),
        write(root / "sites.csv", SITES, sites),
    )


def test_simulated_colour_is_neutral_for_neutral_reflectance() -> None:
    size = len(bench.WAVELENGTHS)
    white, grey, black = bench.simulated_srgb(
        np.array([np.ones(size), np.full(size, 0.18), np.zeros(size)])
    )
    assert white.tolist() == [255, 255, 255]
    assert black.tolist() == [0, 0, 0]
    # 18 % reflectance is sRGB 118 by definition of the transfer curve.
    assert np.abs(grey - 118).max() <= 1


def test_simulated_colour_follows_the_spectrum() -> None:
    red = np.where(np.array(bench.WAVELENGTHS) > 600, 0.6, 0.05)
    colour = bench.simulated_srgb(red)
    assert colour[0] > colour[1] and colour[0] > colour[2]
    beyond_sight = np.where(np.array(bench.WAVELENGTHS) > 740, 0.9, 0.2)
    assert (
        bench.simulated_srgb(beyond_sight).tolist()
        == bench.simulated_srgb(np.full(len(bench.WAVELENGTHS), 0.2)).tolist()
    )


@pytest.mark.parametrize("terms", [{"scan": "JRC License Agreement"}, {"site": "NA"}])
def test_only_openly_licensed_rows_are_admitted(tmp_path: Path, terms: dict[str, str]) -> None:
    with pytest.raises(ValueError, match="no openly licensed sample"):
        bench.load(*files(tmp_path, **terms))  # type: ignore[arg-type]


def test_refused_rows_are_counted_even_when_their_spectrum_is_incomplete(tmp_path: Path) -> None:
    spectra, lab, sites = files(tmp_path)
    rows = list(csv.reader(spectra.open()))
    rows[1][2], rows[1][3] = "JRC License Agreement", "NA"
    rows[2][3:] = ["NA"] * len(bench.WAVELENGTHS)
    write(spectra, rows[0], rows[1:])  # type: ignore[arg-type]
    samples = bench.load(spectra, lab, sites)
    assert (samples.refused_licence, len(samples.collection)) == (1, 2)


def test_nearby_samples_share_a_block_and_a_block_has_one_fold(tmp_path: Path) -> None:
    samples = bench.load(*files(tmp_path, 180))
    assert len(set(samples.block.tolist())) == 60
    fold = bench.folds(samples.block)
    for block in set(samples.block.tolist()):
        assert len(set(fold[samples.block == block].tolist())) == 1
    assert set(fold.tolist()) == set(range(bench.FOLDS))


def test_a_sample_without_any_place_is_refused(tmp_path: Path) -> None:
    spectra, lab, sites = files(tmp_path)
    write(sites, SITES, [[f"s{i}", "CC-BY", *["NA"] * 5] for i in range(4)])
    with pytest.raises(ValueError, match="neither a location nor a site"):
        bench.load(spectra, lab, sites)


def test_report_finds_what_colour_carries_and_reveals_no_sample(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    spectra, lab, sites = files(tmp_path, 1200)
    output = tmp_path / "report.json"
    monkeypatch.setattr(
        sys,
        "argv",
        ["x", "--spectra", str(spectra), "--laboratory", str(lab), "--sites", str(sites)]
        + ["--output", str(output)],
    )
    bench.main()
    text = output.read_text()
    report = json.loads(text)
    scores = {row["target"]: row for row in report["within_collection"]}
    # Carbon was built from brightness and clay from noise.
    assert scores["organic_carbon"]["colour"]["r2"] > 0.9
    assert scores["clay"]["colour"]["r2"] < 0.1
    assert scores["organic_carbon"]["baseline"]["r2"] <= 0.05
    assert "ph_water" not in scores
    assert report["estimator"] is False
    assert "not photographs" in report["colour_source"]
    for private in ("s17", "p17", "20.456", ":20", "latitude"):
        assert private not in text
    with pytest.raises(SystemExit, match="already exists"):
        bench.main()


def test_mineral_soil_score_leaves_out_organic_soil() -> None:
    carbon = np.concatenate([np.linspace(0.1, 11, 1100), np.full(200, 40.0)])
    count = len(carbon)
    samples = bench.Samples(
        np.full(count, "SYNTHETIC"),
        np.array([str(i % 60) for i in range(count)]),
        np.array([curve(0.7 - 0.01 * value) for value in carbon]),
        {
            "organic_carbon": carbon,
            "organic_carbon_mineral": carbon,
            "clay": np.full(count, np.nan),
            "ph_water": np.full(count, np.nan),
        },
        0,
    )
    results, _ = bench.evaluate(samples)
    assert {row["target"]: row["samples"] for row in results} == {
        "organic_carbon": 1300,
        "organic_carbon_mineral": 1100,
    }
