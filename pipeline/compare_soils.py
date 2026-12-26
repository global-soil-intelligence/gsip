"""Say which of two dry soils in one photo looks richer in organic carbon, or decline (WP-LIB-6B).

The whole method is one rule: among dry soils in the same light, the clearly darker one usually
holds more organic carbon. It needs one phone and no card, printer or second device. It returns a
comparison of colour, never an amount, and is not connected to any app, service or public output."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import numpy as np

from pipeline.colour_correction import srgb_to_lab

COMPARISON_VERSION = "darker-is-richer-v1"
# CIE L* units. Chosen on simulated colours of other soils, not on the phone photos.
# ml/phone_pair_benchmark.py reports this and other cut-offs on real photos.
MIN_LIGHTNESS_GAP = 10.0
MIN_PIXELS = 400
MAX_BLOWN_SHARE = 0.05
BLOWN_LEVEL = 250
MIN_MEDIAN_LEVEL = 12

Verdict = Literal["first", "second", "too_close", "retake"]
Reason = Literal["", "not_dry", "too_small", "too_bright", "too_dark"]


@dataclass(frozen=True)
class Comparison:
    verdict: Verdict
    reason: Reason = ""
    # First minus second, CIE L*. Absent when the photo was refused.
    lightness_gap: float | None = None


_MESSAGES: dict[Verdict, str] = {
    "first": "The first soil looks richer in organic carbon.",
    "second": "The second soil looks richer in organic carbon.",
    "too_close": "Too close to call.",
    "retake": "No answer from this photo.",
}
_FIXES: dict[Reason, str] = {
    "": "",
    "not_dry": "Let both soils dry fully first. Damp soil looks darker than it is.",
    "too_small": "Move closer so each soil fills more of the photo.",
    "too_bright": "The photo is too bright. Move both soils into even shade.",
    "too_dark": "The photo is too dark. Move both soils into even daylight.",
}
CAVEAT = (
    "This only holds for two dry soils in one photo, in the same light. "
    "It is an estimate from colour and can be wrong. It is not a laboratory result."
)


def _pixels(region: np.ndarray) -> np.ndarray:
    if region.dtype != np.uint8 or region.shape[-1:] != (3,):
        raise ValueError("a soil region must be 8-bit RGB pixels")
    return region.reshape(-1, 3)


def _problem(pixels: np.ndarray) -> Reason:
    if len(pixels) < MIN_PIXELS:
        return "too_small"
    if float((pixels >= BLOWN_LEVEL).any(axis=1).mean()) > MAX_BLOWN_SHARE:
        return "too_bright"
    if float(np.median(pixels.max(axis=1))) < MIN_MEDIAN_LEVEL:
        return "too_dark"
    return ""


def compare(first: np.ndarray, second: np.ndarray, *, both_dry: bool) -> Comparison:
    """Compare two soil regions cut from the same photo, as 8-bit sRGB pixels.

    `both_dry` is the person's own answer. A photo cannot show it, so there is no default."""

    if not isinstance(both_dry, bool):
        raise TypeError("both_dry must be True or False")
    regions = _pixels(first), _pixels(second)
    if not both_dry:
        return Comparison("retake", "not_dry")
    for pixels in regions:
        if problem := _problem(pixels):
            return Comparison("retake", problem)
    medians = np.array([np.median(pixels, axis=0) for pixels in regions])
    light = srgb_to_lab(medians)[:, 0]
    gap = float(light[0] - light[1])
    if abs(gap) < MIN_LIGHTNESS_GAP:
        return Comparison("too_close", lightness_gap=gap)
    return Comparison("first" if gap < 0 else "second", lightness_gap=gap)


def message(result: Comparison) -> str:
    """What a person would read. An answer always carries the caveat."""

    parts = [_MESSAGES[result.verdict], _FIXES[result.reason]]
    if result.verdict != "retake":
        parts.append(CAVEAT)
    return " ".join(part for part in parts if part)
