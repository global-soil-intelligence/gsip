"""Test the two-soil comparison on real phone photos with laboratory carbon values (WP-LIB-6B).

The photos are other people's open data: 84 dried soils from Maranhao, Brazil, each photographed on
white paper with four phones (Zenodo 10.5281/zenodo.22876123, CC BY 4.0). Each photo holds one soil,
so a pair here is two photos, not one. The main score first matches the two exposures using the
white paper, to stand in for one photo; a harsher score uses the photos exactly as taken.

It writes aggregate scores only: no photo, sample identity, place or laboratory value."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np

from pipeline.compare_soils import COMPARISON_VERSION, MIN_LIGHTNESS_GAP, compare

BENCHMARK_VERSION = "phone-pairs-v1"
SOURCE = "https://doi.org/10.5281/zenodo.22876123"
LICENCE = "CC-BY-4.0"
WORKING_SIDE = 1024
SOIL_RADIUS = 0.7
# Evenly spaced pixels kept per soil; enough for a steady median.
SOIL_PIXELS = 4000
PAPER_RING = (1.25, 1.4)
RESAMPLES = 2000
RATIO_BANDS = ((1.0, 1.5), (1.5, 2.0), (2.0, 3.0), (3.0, float("inf")))

Score = dict[str, float | int | list[float] | None]


@dataclass(frozen=True)
class Photo:
    soil: np.ndarray
    paper: np.ndarray


def find_soil(image: np.ndarray) -> tuple[float, float, float] | None:
    """Centre and radius of the round dish of soil on white paper, in pixels."""

    grey = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    white = float(np.percentile(grey, 92))
    best: tuple[float, tuple[float, float, float]] | None = None
    opening = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))
    for share in (0.55, 0.62, 0.7, 0.76, 0.82, 0.87):
        dark: np.ndarray = (grey < share * white).astype(np.uint8)
        dark = cv2.morphologyEx(dark, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
        dark = cv2.morphologyEx(dark, cv2.MORPH_OPEN, opening)
        outlines, _ = cv2.findContours(dark, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for outline in outlines:
            (x, y), radius = cv2.minEnclosingCircle(outline)
            if not 0.09 * WORKING_SIDE < radius < 0.32 * WORKING_SIDE:
                continue
            roundness = cv2.contourArea(outline) / (np.pi * radius**2)
            if roundness >= 0.8 and (best is None or roundness > best[0] + 0.02):
                best = roundness, (x, y, radius)
    return None if best is None else best[1]


def cut(image: np.ndarray) -> Photo | None:
    """The middle of the dish, and four patches of the paper around it."""

    scale = WORKING_SIDE / max(image.shape[:2])
    small = cv2.resize(image, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    found = find_soil(small)
    if found is None:
        return None
    x, y, radius = found
    rows, columns = np.mgrid[: small.shape[0], : small.shape[1]]
    distance = np.hypot(columns - x, rows - y) / radius
    # Beside, above and below the dish; the printed corner squares sit on the diagonals.
    straight = np.abs(np.sin(2 * np.arctan2(rows - y, columns - x))) < 0.6
    ring = (distance > PAPER_RING[0]) & (distance < PAPER_RING[1]) & straight
    soil = small[distance < SOIL_RADIUS]
    return Photo(soil[:: max(1, len(soil) // SOIL_PIXELS)], small[ring])


def _linear(values: np.ndarray) -> np.ndarray:
    share = values / 255
    return np.asarray(np.where(share <= 0.04045, share / 12.92, ((share + 0.055) / 1.055) ** 2.4))


def match_exposure(first: Photo, second: Photo) -> tuple[np.ndarray, np.ndarray]:
    """Both soils as if one exposure had been used: the paper ends up the same in each."""

    papers = [_linear(np.median(photo.paper, axis=0)) for photo in (first, second)]
    shared = np.sqrt(papers[0] * papers[1])
    matched = []
    for photo, paper in zip((first, second), papers, strict=True):
        light = np.clip(_linear(photo.soil) * shared / paper, 0, 1)
        encoded = np.where(light <= 0.0031308, 12.92 * light, 1.055 * light ** (1 / 2.4) - 0.055)
        matched.append(np.round(encoded * 255).astype(np.uint8))
    return matched[0], matched[1]


def score(called: np.ndarray, right: np.ndarray, pairs: np.ndarray, groups: Sequence[str]) -> Score:
    """Share of answers that were right, and how often an answer was given.

    The interval redraws whole groups (soils, or places), because pairs share soils."""

    if not len(called):
        return {"pairs": 0, "answered_share": None, "right_share": None, "interval_95": None}
    answered = int(called.sum())
    result: Score = {
        "pairs": len(called),
        "answered": answered,
        "answered_share": round(float(called.mean()), 3),
        "right_share": round(float(right[called].mean()), 3) if answered else None,
        "interval_95": None,
    }
    if not answered:
        return result
    names, group = np.unique(np.asarray(groups), return_inverse=True)
    generator = np.random.default_rng(20261226)
    shares = []
    for _ in range(RESAMPLES):
        drawn = np.bincount(generator.integers(0, len(names), len(names)), minlength=len(names))[
            group
        ]
        weight = (drawn[pairs[:, 0]] * drawn[pairs[:, 1]])[called]
        if weight.sum():
            shares.append(float((right[called] * weight).sum() / weight.sum()))
    low, high = np.quantile(shares, (0.025, 0.975))
    result["interval_95"] = [round(float(low), 3), round(float(high), 3)]
    return result


def judge(
    first: Sequence[Photo], second: Sequence[Photo], pairs: np.ndarray, *, match: bool
) -> np.ndarray:
    """1 where the engine picks the first soil, -1 the second, 0 too close, 2 refused."""

    code = {"first": 1, "second": -1, "too_close": 0, "retake": 2}
    out = []
    for one, two in pairs:
        a, b = first[one], second[two]
        soils = match_exposure(a, b) if match else (a.soil, b.soil)
        out.append(code[compare(*soils, both_dry=True).verdict])
    return np.array(out)


def evaluate(
    phones: dict[str, list[Photo]], carbon: np.ndarray, places: Sequence[str]
) -> dict[str, object]:
    count = len(carbon)
    if any(len(photos) != count for photos in phones.values()) or len(places) != count:
        raise ValueError("every phone needs one photo of every soil")
    every = np.array([(i, j) for i in range(count) for j in range(i + 1, count)])
    pairs = every[carbon[every[:, 0]] != carbon[every[:, 1]]]
    one, two = carbon[pairs[:, 0]], carbon[pairs[:, 1]]
    truth = np.where(one > two, 1, -1)
    ratio = np.maximum(one, two) / np.maximum(np.minimum(one, two), 1e-9)
    place = np.asarray(places)
    near = place[pairs[:, 0]] == place[pairs[:, 1]]
    soils = [str(number) for number in range(count)]

    def scored(verdicts: np.ndarray, keep: np.ndarray, groups: Sequence[str]) -> Score:
        called = np.isin(verdicts[keep], (1, -1))
        return score(called, verdicts[keep] == truth[keep], pairs[keep], groups)

    everything = np.ones(len(pairs), bool)
    same_phone = []
    for name, photos in phones.items():
        matched = judge(photos, photos, pairs, match=True)
        taken = judge(photos, photos, pairs, match=False)
        same_phone.append(
            {
                "phone": name,
                "matched_exposure": scored(matched, everything, soils),
                "matched_exposure_by_place": scored(matched, everything, list(places)),
                "as_taken": scored(taken, everything, soils),
                "refused_as_taken": int((taken == 2).sum()),
                "same_place": scored(matched, near, soils),
                "different_place": scored(matched, ~near, soils),
                "by_carbon_ratio": [
                    {
                        "from": low,
                        "below": high if np.isfinite(high) else None,
                        **scored(matched, (ratio >= low) & (ratio < high), soils),
                    }
                    for low, high in RATIO_BANDS
                ],
            }
        )
    names = list(phones)
    identical = np.array([(number, number) for number in range(count)])
    across = []
    for at, left in enumerate(names):
        for right in names[at + 1 :]:
            a, b = phones[left], phones[right]
            repeat = [judge(a, b, identical, match=flag) for flag in (True, False)]
            across.append(
                {
                    "phones": [left, right],
                    "matched_exposure": scored(judge(a, b, pairs, match=True), everything, soils),
                    "as_taken": scored(judge(a, b, pairs, match=False), everything, soils),
                    # The same soil twice must never get a winner.
                    "same_soil_wrongly_ranked_matched": int(np.isin(repeat[0], (1, -1)).sum()),
                    "same_soil_wrongly_ranked_as_taken": int(np.isin(repeat[1], (1, -1)).sum()),
                }
            )
    return {"soils": count, "one_phone": same_phone, "two_phones": across}


def _rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def load(
    images: Path, index: Path, reference: Path
) -> tuple[dict[str, list[Photo]], np.ndarray, list[str]]:
    """Read every indexed photo, checking its published hash. Nothing is skipped quietly."""

    carbon = {row["sample_id"]: float(row["SOC_g_kg"]) for row in _rows(reference)}
    names = sorted(carbon)
    values = np.array([carbon[name] for name in names])
    if not np.all(np.isfinite(values) & (values > 0)):
        raise ValueError("a laboratory carbon value is missing or not positive")
    listed = {(row["device"], row["sample_id"]): row for row in _rows(index)}
    phones: dict[str, list[Photo]] = {}
    for device in sorted({device for device, _ in listed}):
        photos: list[Photo] = []
        for name in names:
            row = listed.get((device, name))
            if row is None:
                raise ValueError(f"phone {device} has no photo of one soil")
            data = (images / f"device{device}" / Path(row["archive_path"]).name).read_bytes()
            if hashlib.sha256(data).hexdigest() != row["sha256"]:
                raise ValueError("a photo does not match its published hash")
            decoded = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
            photo = None if decoded is None else cut(cv2.cvtColor(decoded, cv2.COLOR_BGR2RGB))
            if photo is None:
                raise ValueError(f"no soil found in photo {len(photos) + 1} of phone {device}")
            photos.append(photo)
        phones[device] = photos
    return phones, values, [name.split("_")[1] for name in names]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--images", type=Path, required=True, help="holds device1 to device4")
    parser.add_argument("--index", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args()
    if arguments.output.exists():
        raise SystemExit("the output already exists")
    phones, carbon, places = load(arguments.images, arguments.index, arguments.reference)
    report = {
        "benchmark_version": BENCHMARK_VERSION,
        "comparison_version": COMPARISON_VERSION,
        "min_lightness_gap": MIN_LIGHTNESS_GAP,
        "source": SOURCE,
        "licence": LICENCE,
        "pairs_are": "two photos of one soil each; never one photo of two soils",
        "guessing_scores": 0.5,
        **evaluate(phones, carbon, places),
    }
    arguments.output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
