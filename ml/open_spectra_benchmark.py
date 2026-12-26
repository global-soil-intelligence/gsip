"""How much soil colour alone can say, measured on openly licensed laboratory spectra (WP-LIB-6A).

The Open Soil Spectral Library holds reflectance spectra and laboratory values for the same soil
samples. This module works out the colour each spectrum would have under standard daylight, then
asks how well that colour predicts the laboratory value. The colours are simulated from prepared
laboratory samples. They are not photographs, and a field photograph will usually do worse.

It writes aggregate scores only: no location, sample identity, prediction or reusable model."""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import math
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import TypedDict

import numpy as np

from pipeline.colour_correction import srgb_to_lab

BENCHMARK_VERSION = "open-spectra-colour-v1"
# Rows under any other terms are never read into the benchmark, whatever file they arrive in.
ADMITTED_LICENCES = frozenset({"CC-BY"})
FOLDS = 5
NEIGHBOURS = 50
INTERVAL = (0.05, 0.95)
RIDGE = 1.0
MIN_SAMPLES = 1000
MIN_BLOCKS = 50

# nm, then the CIE 1931 2-degree observer (x, y, z) and the CIE D65 illuminant.
_OBSERVER_D65 = (
    (380, 0.001368, 3.9e-05, 0.00645, 49.9755),
    (390, 0.004243, 0.00012, 0.02005, 54.6482),
    (400, 0.01431, 0.000396, 0.06785, 82.7549),
    (410, 0.04351, 0.00121, 0.2074, 91.486),
    (420, 0.13438, 0.004, 0.6456, 93.4318),
    (430, 0.2839, 0.0116, 1.3856, 86.6823),
    (440, 0.34828, 0.023, 1.74706, 104.865),
    (450, 0.3362, 0.038, 1.77211, 117.008),
    (460, 0.2908, 0.06, 1.6692, 117.812),
    (470, 0.19536, 0.09098, 1.28764, 114.861),
    (480, 0.09564, 0.13902, 0.81295, 115.923),
    (490, 0.03201, 0.20802, 0.46518, 108.811),
    (500, 0.0049, 0.323, 0.272, 109.354),
    (510, 0.0093, 0.503, 0.1582, 107.802),
    (520, 0.06327, 0.71, 0.07825, 104.79),
    (530, 0.1655, 0.862, 0.04216, 107.689),
    (540, 0.2904, 0.954, 0.0203, 104.405),
    (550, 0.43345, 0.99495, 0.00875, 104.046),
    (560, 0.5945, 0.995, 0.0039, 100),
    (570, 0.7621, 0.952, 0.0021, 96.3342),
    (580, 0.9163, 0.87, 0.00165, 95.788),
    (590, 1.0263, 0.757, 0.0011, 88.6856),
    (600, 1.0622, 0.631, 0.0008, 90.0062),
    (610, 1.0026, 0.503, 0.00034, 89.5991),
    (620, 0.85445, 0.381, 0.00019, 87.6987),
    (630, 0.6424, 0.265, 5e-05, 83.2886),
    (640, 0.4479, 0.175, 2e-05, 83.6992),
    (650, 0.2835, 0.107, 2.11758e-22, 80.0268),
    (660, 0.1649, 0.061, 0, 80.2146),
    (670, 0.0874, 0.032, 0, 82.2778),
    (680, 0.04677, 0.017, 0, 78.2842),
    (690, 0.0227, 0.00821, 0, 69.7213),
    (700, 0.0113592, 0.004102, 0, 71.6091),
    (710, 0.00579035, 0.002091, 0, 74.349),
    (720, 0.00289933, 0.001047, 0, 61.604),
    (730, 0.00143997, 0.00052, 0, 69.8856),
)
_VISIBLE = tuple(int(row[0]) for row in _OBSERVER_D65)
WAVELENGTHS = tuple(range(380, 2451, 10))
D65_WHITE = np.array([0.95047, 1.0, 1.08883])
_XYZ_TO_LINEAR_SRGB = np.linalg.inv(
    np.array(
        [
            [0.4124564, 0.3575761, 0.1804375],
            [0.2126729, 0.7151522, 0.0721750],
            [0.0193339, 0.1191920, 0.9503041],
        ]
    )
)


@dataclass(frozen=True)
class Target:
    column: str
    unit: str
    log: bool
    # Score only samples at or below this laboratory value.
    maximum: float = math.inf


TARGETS = {
    "organic_carbon": Target("oc_usda.c729_w.pct", "% by weight", True),
    # Peat and litter are far darker and richer than mineral soil, and flatter the score above.
    "organic_carbon_mineral": Target("oc_usda.c729_w.pct", "% by weight", True, 12.0),
    "clay": Target("clay.tot_usda.a334_w.pct", "% by weight", False),
    "ph_water": Target("ph.h2o_usda.a268_index", "pH", False),
}


class Score(TypedDict):
    # On the fitted scale, which is log(1 + value) for carbon.
    r2: float
    r2_in_units: float
    median_absolute_error: float


class ColourScore(Score):
    interval_coverage: float
    interval_median_width: float


class Result(TypedDict):
    collection: str
    target: str
    unit: str
    samples: int
    blocks: int
    baseline: ColourScore
    colour: ColourScore
    spectrum: Score


class Transfer(TypedDict):
    trained_on: str
    scored_on: str
    target: str
    samples: int
    colour: ColourScore
    spectrum: Score


@dataclass(frozen=True)
class Samples:
    collection: np.ndarray
    block: np.ndarray
    reflectance: np.ndarray
    values: dict[str, np.ndarray]
    refused_licence: int


def simulated_srgb(reflectance: np.ndarray) -> np.ndarray:
    """8-bit sRGB colour of reflectance spectra on ``WAVELENGTHS`` under D65."""

    table = np.array(_OBSERVER_D65)
    weights = table[:, 1:4] * table[:, 4:5]
    visible = np.asarray(reflectance, dtype=np.float64)[..., : len(_VISIBLE)]
    # Scaled so that a perfect white reflector lands exactly on the sRGB white point.
    xyz = visible @ weights / weights.sum(axis=0) * D65_WHITE
    linear = np.clip(xyz @ _XYZ_TO_LINEAR_SRGB.T, 0.0, 1.0)
    encoded = np.where(linear <= 0.0031308, linear * 12.92, 1.055 * linear ** (1 / 2.4) - 0.055)
    return np.asarray(np.round(encoded * 255.0))


def _rows(path: Path, columns: list[str]) -> Iterator[list[str]]:
    opener: Callable[..., object] = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8", newline="") as source:  # type: ignore[attr-defined]
        reader = csv.reader(source)
        header = next(reader)
        missing = [name for name in columns if name not in header]
        if missing:
            raise ValueError(f"{path.name} lacks the column {missing[0]}")
        index = [header.index(name) for name in columns]
        for row in reader:
            yield [row[i] for i in index]


def _number(text: str) -> float:
    try:
        value = float(text)
    except ValueError:
        return math.nan
    return value if math.isfinite(value) else math.nan


def _block(collection: str, site: list[str]) -> str:
    """One-degree cell of the point, else of the county; else the site. Never leaves memory."""

    for latitude, longitude in ((site[1], site[2]), (site[3], site[4])):
        lat, lon = _number(latitude), _number(longitude)
        if not math.isnan(lat) and not math.isnan(lon):
            return f"{math.floor(lat)}:{math.floor(lon)}"
    if site[5] in ("", "NA"):
        raise ValueError("a sample has neither a location nor a site to group it by")
    return f"{collection}:{site[5]}"


def load(spectra: Path, laboratory: Path, sites: Path) -> Samples:
    key = "id.layer_uuid_txt"
    site_rows = {
        row[0]: row[1:]
        for row in _rows(
            sites,
            [
                key,
                "dataset.license.title_ascii_txt",
                "latitude.point_wgs84_dd",
                "longitude.point_wgs84_dd",
                "latitude.county_wgs84_dd",
                "longitude.county_wgs84_dd",
                "id.dataset.site_ascii_txt",
            ],
        )
    }
    lab_columns = [target.column for target in TARGETS.values()]
    lab_rows = {row[0]: row[1:] for row in _rows(laboratory, [key, *lab_columns])}
    collections: list[str] = []
    blocks: list[str] = []
    curves: list[list[float]] = []
    values: list[list[float]] = []
    seen: set[str] = set()
    refused = 0
    fields = [key, "dataset.code_ascii_txt", "scan.visnir.license.title_ascii_txt"]
    for row in _rows(spectra, [*fields, *(f"scan_visnir.{nm}_ref" for nm in WAVELENGTHS)]):
        curve = [_number(text) for text in row[3:]]
        # The combined file has a row for every sample, most without a visible spectrum.
        if all(math.isnan(value) for value in curve):
            continue
        site, lab = site_rows.get(row[0]), lab_rows.get(row[0])
        if site is None or lab is None:
            continue
        if row[2] not in ADMITTED_LICENCES or site[0] not in ADMITTED_LICENCES:
            refused += 1
            continue
        if any(math.isnan(value) or not 0.0 < value <= 1.0 for value in curve):
            continue
        if row[0] in seen:
            raise ValueError("a sample appears twice in the spectra")
        seen.add(row[0])
        collections.append(row[1])
        blocks.append(_block(row[1], site))
        curves.append(curve)
        values.append([_number(text) for text in lab])
    if not curves:
        raise ValueError("no openly licensed sample has a complete visible spectrum")
    table = np.array(values)
    return Samples(
        np.array(collections),
        np.array(blocks),
        np.array(curves),
        {name: table[:, i] for i, name in enumerate(TARGETS)},
        refused,
    )


def folds(blocks: np.ndarray) -> np.ndarray:
    """A fold per sample, fixed by its block, so one place is never on both sides."""

    return np.array(
        [
            int.from_bytes(hashlib.sha256(f"{BENCHMARK_VERSION}:{block}".encode()).digest()[:4])
            % FOLDS
            for block in blocks
        ]
    )


def nearest_colours(
    train: np.ndarray, target: np.ndarray, query: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Median and interval of the laboratory values with the most similar colours."""

    output = np.empty((len(query), 3))
    for start in range(0, len(query), 512):
        part = query[start : start + 512]
        distance = ((part[:, None, :] - train[None, :, :]) ** 2).sum(axis=2)
        nearest = np.argpartition(distance, NEIGHBOURS - 1, axis=1)[:, :NEIGHBOURS]
        output[start : start + 512] = np.quantile(target[nearest], (0.5, *INTERVAL), axis=1).T
    return output[:, 0], output[:, 1], output[:, 2]


def spectrum_ridge(train: np.ndarray, target: np.ndarray, query: np.ndarray) -> np.ndarray:
    """Linear reference that sees the whole spectrum, as absorbance."""

    x, q = -np.log10(train), -np.log10(query)
    mean, scale = x.mean(axis=0), x.std(axis=0)
    scale[scale == 0] = 1.0
    x, q = (x - mean) / scale, (q - mean) / scale
    weights = np.linalg.solve(x.T @ x + RIDGE * np.eye(x.shape[1]), x.T @ (target - target.mean()))
    guess: np.ndarray = q @ weights + target.mean()
    return guess


def _score(truth: np.ndarray, guess: np.ndarray, log: bool) -> Score:
    total = float(((truth - truth.mean()) ** 2).sum())
    if total == 0:
        raise ValueError("the laboratory values do not vary")
    actual = np.expm1(truth) if log else truth
    natural = actual - np.expm1(guess) if log else truth - guess
    spread = float(((actual - actual.mean()) ** 2).sum())
    return {
        "r2": round(1 - float(((truth - guess) ** 2).sum()) / total, 3),
        "r2_in_units": round(1 - float((natural**2).sum()) / spread, 3),
        "median_absolute_error": round(float(np.median(np.abs(natural))), 3),
    }


def _interval_score(
    truth: np.ndarray, guess: np.ndarray, low: np.ndarray, high: np.ndarray, *, log: bool
) -> ColourScore:
    width = np.expm1(high) - np.expm1(low) if log else high - low
    return {
        **_score(truth, guess, log),
        "interval_coverage": round(float(((truth >= low) & (truth <= high)).mean()), 3),
        "interval_median_width": round(float(np.median(width)), 3),
    }


def _prepared(samples: Samples, name: str, mask: np.ndarray) -> np.ndarray:
    values = samples.values[name][mask]
    return np.asarray(np.log1p(values) if TARGETS[name].log else values)


def evaluate(samples: Samples) -> tuple[list[Result], list[Transfer]]:
    lab_colour = srgb_to_lab(simulated_srgb(samples.reflectance))
    names = sorted(set(samples.collection.tolist()))
    results: list[Result] = []
    transfers: list[Transfer] = []
    for target_name, target in TARGETS.items():
        # A missing value compares false.
        known = samples.values[target_name] <= target.maximum
        eligible: list[str] = []
        for collection in names:
            mask = known & (samples.collection == collection)
            blocks = samples.block[mask]
            if mask.sum() < MIN_SAMPLES or len(set(blocks.tolist())) < MIN_BLOCKS:
                continue
            eligible.append(collection)
            truth = _prepared(samples, target_name, mask)
            colour, spectra, fold = lab_colour[mask], samples.reflectance[mask], folds(blocks)
            base, seen = np.empty((len(truth), 3)), np.empty((len(truth), 3))
            full = np.empty(len(truth))
            for number in range(FOLDS):
                test, train = fold == number, fold != number
                base[test] = np.quantile(truth[train], (0.5, *INTERVAL))
                seen[test] = np.stack(
                    nearest_colours(colour[train], truth[train], colour[test]), axis=1
                )
                full[test] = spectrum_ridge(spectra[train], truth[train], spectra[test])
            results.append(
                {
                    "collection": collection,
                    "target": target_name,
                    "unit": target.unit,
                    "samples": int(mask.sum()),
                    "blocks": len(set(blocks.tolist())),
                    "baseline": _interval_score(truth, *base.T, log=target.log),
                    "colour": _interval_score(truth, *seen.T, log=target.log),
                    "spectrum": _score(truth, full, target.log),
                }
            )
        for source in eligible:
            for other in eligible:
                if source == other:
                    continue
                train = known & (samples.collection == source)
                test = known & (samples.collection == other)
                fitted = _prepared(samples, target_name, train)
                truth = _prepared(samples, target_name, test)
                guess = nearest_colours(lab_colour[train], fitted, lab_colour[test])
                full = spectrum_ridge(samples.reflectance[train], fitted, samples.reflectance[test])
                transfers.append(
                    {
                        "trained_on": source,
                        "scored_on": other,
                        "target": target_name,
                        "samples": int(test.sum()),
                        "colour": _interval_score(truth, *guess, log=target.log),
                        "spectrum": _score(truth, full, target.log),
                    }
                )
    if not results:
        raise ValueError("no collection has enough samples and places to score")
    return results, transfers


def _digest(path: Path) -> str:
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spectra", type=Path, required=True)
    parser.add_argument("--laboratory", type=Path, required=True)
    parser.add_argument("--sites", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args()
    if arguments.output.exists():
        raise SystemExit("the output already exists")
    samples = load(arguments.spectra, arguments.laboratory, arguments.sites)
    results, transfers = evaluate(samples)
    report = {
        "benchmark_version": BENCHMARK_VERSION,
        "colour_source": "simulated from laboratory spectra; not photographs",
        "estimator": False,
        "admitted_licences": sorted(ADMITTED_LICENCES),
        "settings": {
            "grouping": "one-degree cell of the point, else of the county, else the site",
            "folds": FOLDS,
            "neighbours": NEIGHBOURS,
            "interval": INTERVAL,
            "ridge": RIDGE,
            "targets": {
                name: {
                    "column": target.column,
                    "scale": "log(1 + value)" if target.log else "as measured",
                    "maximum": target.maximum if math.isfinite(target.maximum) else None,
                }
                for name, target in TARGETS.items()
            },
        },
        "samples_admitted": len(samples.collection),
        "samples_refused_for_licence": samples.refused_licence,
        "inputs_sha256": {
            name: _digest(getattr(arguments, name)) for name in ("spectra", "laboratory", "sites")
        },
        "numpy_version": np.__version__,
        "within_collection": results,
        "between_collections": transfers,
    }
    arguments.output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
