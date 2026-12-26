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
# Reported so a reader can see what the engine's own cut-off buys, and what it costs.
CUT_OFFS = (0.0, 3.0, 6.0, 10.0, 15.0)
LIGHT_KEPT = (0.8, 0.7, 0.6, 0.5)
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
    paper = small[ring]
    if not len(paper):
        return None
    return Photo(soil[:: max(1, len(soil) // SOIL_PIXELS)], paper)


def _linear(values: np.ndarray) -> np.ndarray:
    share = values / 255
    return np.asarray(np.where(share <= 0.04045, share / 12.92, ((share + 0.055) / 1.055) ** 2.4))


def _encoded(light: np.ndarray) -> np.ndarray:
    light = np.clip(light, 0, 1)
    values = np.where(light <= 0.0031308, 12.92 * light, 1.055 * light ** (1 / 2.4) - 0.055)
    return np.asarray(np.round(values * 255), np.uint8)


def match_exposure(first: Photo, second: Photo) -> tuple[np.ndarray, np.ndarray]:
    """Both soils as if one exposure had been used: the paper ends up the same in each."""

    one, two = (_linear(np.median(photo.paper, axis=0)) for photo in (first, second))
    shared = np.sqrt(one * two)
    return (
        _encoded(_linear(first.soil) * shared / one),
        _encoded(_linear(second.soil) * shared / two),
    )


def score(called: np.ndarray, right: np.ndarray, pairs: np.ndarray, soils: int) -> Score:
    """How often an answer was given, and how often it was right.

    The interval redraws whole soils, because pairs share soils."""

    answered = int(called.sum())
    correct = int((called & right).sum())
    result: Score = {
        "pairs": len(called),
        "answered": answered,
        "right": correct,
        "answered_share": answered / len(called) if len(called) else None,
        "right_share": correct / answered if answered else None,
        "interval_95": None,
    }
    if not answered:
        return result
    generator = np.random.default_rng(20261226)
    hits, one, two = right[called], pairs[called, 0], pairs[called, 1]
    shares = []
    for _ in range(RESAMPLES):
        drawn = np.bincount(generator.integers(0, soils, soils), minlength=soils)
        weight = drawn[one] * drawn[two]
        if weight.sum():
            shares.append(float((hits * weight).sum() / weight.sum()))
    if shares:
        result["interval_95"] = [float(value) for value in np.quantile(shares, (0.025, 0.975))]
    return result


@dataclass(frozen=True)
class Judged:
    """1 where the engine picks the first soil, -1 the second, 0 too close, 2 refused."""

    verdict: np.ndarray
    # First minus second; not a number where the engine refused.
    gap: np.ndarray


def judge(
    first: Sequence[Photo], second: Sequence[Photo], pairs: np.ndarray, *, match: bool
) -> Judged:
    code = {"first": 1, "second": -1, "too_close": 0, "retake": 2}
    verdicts, gaps = [], []
    for one, two in pairs:
        a, b = first[one], second[two]
        soils = match_exposure(a, b) if match else (a.soil, b.soil)
        result = compare(*soils, both_dry=True)
        verdicts.append(code[result.verdict])
        gaps.append(np.nan if result.lightness_gap is None else result.lightness_gap)
    return Judged(np.array(verdicts), np.array(gaps, dtype=np.float64))


def darkened(photos: Sequence[Photo], kept: float) -> int:
    """Soils the engine ranks above themselves once one copy keeps only `kept` of its light.

    A rough stand-in for damp, which darkens soil. It is arithmetic, not a photo of damp soil."""

    return sum(
        compare(_encoded(_linear(photo.soil) * kept), photo.soil, both_dry=True).verdict == "first"
        for photo in photos
    )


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
    ratio = np.maximum(one, two) / np.minimum(one, two)
    place = np.asarray(places)
    near = place[pairs[:, 0]] == place[pairs[:, 1]]

    def scored(verdict: np.ndarray, keep: np.ndarray | None = None) -> Score:
        kept = np.ones(len(pairs), bool) if keep is None else keep
        called = np.isin(verdict[kept], (1, -1))
        return score(called, verdict[kept] == truth[kept], pairs[kept], count)

    def at_cut_off(gap: np.ndarray, cut_off: float) -> Score:
        # An exact tie has no darker side, so it is never an answer.
        called = (np.abs(gap) >= cut_off) & (gap != 0)
        return scored(np.where(called, np.where(gap < 0, 1, -1), 0))

    same_phone = []
    for name, photos in phones.items():
        matched = judge(photos, photos, pairs, match=True)
        taken = judge(photos, photos, pairs, match=False)
        same_phone.append(
            {
                "phone": name,
                "matched_exposure": scored(matched.verdict),
                "as_taken": scored(taken.verdict),
                "refused_matched": int((matched.verdict == 2).sum()),
                "refused_as_taken": int((taken.verdict == 2).sum()),
                "same_place": scored(matched.verdict, near),
                "different_place": scored(matched.verdict, ~near),
                "by_cut_off": [
                    {"cut_off": cut_off, **at_cut_off(matched.gap, cut_off)} for cut_off in CUT_OFFS
                ],
                "by_carbon_ratio": [
                    {
                        "from": low,
                        "below": high if np.isfinite(high) else None,
                        **scored(matched.verdict, (ratio >= low) & (ratio < high)),
                    }
                    for low, high in RATIO_BANDS
                ],
                "darkened_copy_called_richer": [
                    {"light_kept": kept, "soils": darkened(photos, kept)} for kept in LIGHT_KEPT
                ],
            }
        )
    names = list(phones)
    identical = np.array([(number, number) for number in range(count)])
    across = []
    for at, left in enumerate(names):
        for right in names[at + 1 :]:
            a, b = phones[left], phones[right]
            entry: dict[str, object] = {"phones": [left, right]}
            for label, match in (("matched_exposure", True), ("as_taken", False)):
                entry[label] = scored(judge(a, b, pairs, match=match).verdict)
                # The same soil twice must never get a winner.
                itself = judge(a, b, identical, match=match).verdict
                entry[f"same_soil_ranked_{label}"] = int(np.isin(itself, (1, -1)).sum())
            across.append(entry)
    return {"soils": count, "one_phone": same_phone, "two_phones": across}


def _rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def load(
    images: Path, index: Path, reference: Path
) -> tuple[dict[str, list[Photo]], np.ndarray, list[str]]:
    """Read every indexed photo, checking its published hash. Anything unexpected stops the run."""

    values_read = _rows(reference)
    carbon = {row["sample_id"]: float(row["SOC_g_kg"]) for row in values_read}
    names = sorted(carbon)
    values = np.array([carbon[name] for name in names])
    if not np.all(np.isfinite(values) & (values > 0)):
        raise ValueError("a laboratory carbon value is missing or not positive")
    entries = _rows(index)
    listed = {(row["device"], row["sample_id"]): row for row in entries}
    if len(carbon) != len(values_read) or len(listed) != len(entries):
        raise ValueError("a soil or photo is listed twice")
    if {name for _, name in listed} - set(carbon):
        raise ValueError("a photo has no laboratory value")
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
