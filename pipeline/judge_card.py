"""Read a commercial 24-patch colour card, as an independent judge only (WP-COLLECT-7).

The bench test compares GSIP's colour normalisation with a card the normalisation never saw. This
reader is not used by photo QA, capture or release, and never supplies a reference to a fit. The
finder is OpenCV's own, from the package GSIP already depends on."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import cast

import cv2
import numpy as np

from pipeline.cards import Rgb

ROWS, COLUMNS = 4, 6
# Reading order from the dark-skin corner; the last six are the neutrals, light to dark.
PATCH_NAMES = (
    *("dark skin", "light skin", "blue sky", "foliage", "blue flower", "bluish green"),
    *("orange", "purplish blue", "moderate red", "purple", "yellow green", "orange yellow"),
    *("blue", "green", "red", "yellow", "magenta", "cyan"),
    *("white 9.5", "neutral 8", "neutral 6.5", "neutral 5", "neutral 3.5", "black 2"),
)
FINDER_SIDE = 1600
MAX_CANDIDATES = 4
PATCH_INSET = 0.3


def _median(image: np.ndarray, quad: np.ndarray) -> Rgb | None:
    """Median RGB of the middle of one patch, or None when it leaves the photo."""

    centre = quad.mean(axis=0)
    middle = centre + (quad - centre) * (1 - 2 * PATCH_INSET)
    height, width = image.shape[:2]
    low, high = middle.min(axis=0), middle.max(axis=0)
    if low.min() < 0 or high[0] > width - 1 or high[1] > height - 1:
        return None
    x0, y0 = np.floor(low).astype(int)
    x1, y1 = np.ceil(high).astype(int) + 1
    window = image[y0:y1, x0:x1]
    mask = np.zeros(window.shape[:2], np.uint8)
    cv2.fillConvexPoly(mask, np.round(middle - (x0, y0)).astype(np.int32), 1)
    pixels = window[mask.astype(bool)]
    if len(pixels) < 9:
        return None
    return cast(Rgb, tuple(int(round(float(value))) for value in np.median(pixels, axis=0)[::-1]))


def _plausible(patches: dict[str, Rgb]) -> bool:
    """The neutral row must fall from white to black, and known hues must lean the right way.

    Hues are judged against the neutral 5 patch, so a colour cast does not decide the answer."""

    neutral = [sum(patches[name]) for name in PATCH_NAMES[18:]]
    if any(after >= before for before, after in zip(neutral, neutral[1:], strict=False)):
        return False
    grey = np.maximum(np.array(patches["neutral 5"], dtype=np.float64), 1.0)

    def balance(name: str) -> np.ndarray:
        return np.array(patches[name], dtype=np.float64) / grey

    red, green, blue = balance("red"), balance("green"), balance("blue")
    return bool(red[0] > red[1:].max() and green[1] > green[0] and blue[2] > blue[:2].max())


def read_judge_card(image: np.ndarray) -> dict[str, Rgb] | None:
    """The 24 patches as photographed, or None unless exactly one whole card is readable."""

    scale = min(1.0, FINDER_SIDE / max(image.shape[:2]))
    small = (
        cv2.resize(image, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
        if scale < 1
        else image
    )
    finder = cv2.mcc.CCheckerDetector.create()
    if not finder.process(small, cv2.mcc.MCC24, MAX_CANDIDATES):
        return None
    readings: list[tuple[np.ndarray, dict[str, Rgb]]] = []
    for checker in finder.getListColorChecker():
        quads = np.asarray(checker.getColorCharts(), dtype=np.float64).reshape(-1, 4, 2) / scale
        if len(quads) != ROWS * COLUMNS:
            continue
        medians = [_median(image, quad) for quad in quads]
        if any(value is None for value in medians):
            continue
        patches = dict(zip(PATCH_NAMES, cast(list[Rgb], medians), strict=True))
        if not _plausible(patches):
            continue
        # The finder often reports one card several times.
        centre = quads.reshape(-1, 2).mean(axis=0)
        reach = float(np.ptp(quads.reshape(-1, 2), axis=0).max()) / 2
        if all(np.linalg.norm(centre - other) > reach for other, _ in readings):
            readings.append((centre, patches))
    return readings[0][1] if len(readings) == 1 else None


def load_reference(path: Path) -> dict[str, Rgb]:
    """The maker's reference values: a CSV with the columns patch, r, g, b (sRGB, 0 to 255)."""

    with path.open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))
    try:
        values = {
            row["patch"].strip().lower(): (int(row["r"]), int(row["g"]), int(row["b"]))
            for row in rows
        }
    except (KeyError, TypeError, ValueError, AttributeError) as error:
        raise ValueError("the reference file needs the columns patch, r, g, b") from error
    if set(values) != set(PATCH_NAMES) or len(rows) != len(PATCH_NAMES):
        raise ValueError(f"the reference file needs these patches once each: {PATCH_NAMES}")
    if any(not 0 <= part <= 255 for value in values.values() for part in value):
        raise ValueError("reference values run from 0 to 255")
    return values
