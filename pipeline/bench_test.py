"""Plan and score the first bench test of GSIP's reference cards (WP-COLLECT-7).

    uv run python -m pipeline.bench_test plan    ~/gsip-bench --set small
    uv run python -m pipeline.bench_test collect ~/gsip-bench
    uv run python -m pipeline.bench_test score   ~/gsip-bench

``plan`` writes a shot list. ``collect`` copies the photos in ``phone-1``, ``phone-2`` and so on to
their names on that list, in the order they were taken. ``score`` reads them and writes a report.

Everything stays in that folder, which must be outside this repository: photos, previews and the
per-photo sheet are private. Only ``report.md`` and ``report.json``, which hold no file name, are
meant to be shared. A photograph is an RGB observation; nothing here estimates a soil property.

Scores and targets are those of ``docs/validation-plan.md``, written before any photo was taken."""

from __future__ import annotations

import argparse
import csv
import json
import re
import shutil
from collections import defaultdict
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, field
from itertools import combinations
from pathlib import Path

import cv2
import numpy as np
from PIL import ExifTags, Image

from card import design as a6
from card import node_design as node
from pipeline.capture_acquisition import calibration_digest
from pipeline.cards import Rgb, find_cards
from pipeline.colour_correction import Correction, apply, srgb_to_lab
from pipeline.judge_card import load_reference, read_judge_card
from pipeline.qa_cards import evaluate_photo_with_cards

BENCH_VERSION = "gsip-bench-v1"
COLUMNS = ("photo", "phone", "sample", "light", "card", "rule", "repeat", "camera")
# The standard procedure locks white balance and exposure. Most stock camera apps cannot.
CAMERAS = ("locked", "automatic")
DIFFUSE = ("open-shade", "overcast", "diffuser", "indoor-lamp")
SUN = "direct-sun"
MAIN_CARD = "a6-1"
CARDS = {"a6-1": "a6", "a6-2": "a6", "node": "node", "none": None}
RULES = (
    *("auto-white-balance", "auto-exposure", "hdr-on", "flash-on", "filter-on", "camera-tilted"),
    *("too-close", "too-far", "card-tilted", "card-half-in-sun", "finger-on-patch"),
)
KEPT = "kept"
REPEATS = 3
# The soil square, in the plane of the card: its centre is this far right of the card's right edge,
# level with the card's middle. A 10 cm tray then sits 25 mm from the card.
SOIL_OFFSET_MM = 75.0
SOIL_SIDE_MM = 30.0
MIN_SOIL_PIXELS = 400
MIN_GROUPS = 3
# A target is only judged when this share of the planned comparisons could be made. Otherwise the
# photos that failed normalisation would silently leave the result.
MIN_COVERAGE = 0.8

Lab = np.ndarray


@dataclass(frozen=True)
class Shot:
    photo: str
    phone: str
    sample: str
    light: str
    card: str
    rule: str
    repeat: int
    camera: str = "locked"


@dataclass
class Reading:
    shot: Shot
    outcome: str  # read, refused or not-found
    normalised: bool = False
    residual: float | None = None
    before: Lab | None = None
    after: Lab | None = None
    judge_before: dict[str, Rgb] | None = None
    judge_after: dict[str, np.ndarray] = field(default_factory=dict)
    repeatable: bool = True


def small_set(camera: str = "automatic") -> list[Shot]:
    """44 photos: 2 phones, 3 soils, 2 diffuse lights, one soil in direct sun, 2 with no card."""

    cells = [
        (phone, sample, light, MAIN_CARD)
        for phone in ("phone-1", "phone-2")
        for sample, light in [
            ("soil-1", SUN),
            *((f"soil-{i}", light) for light in ("open-shade", "indoor-lamp") for i in (1, 2, 3)),
        ]
    ]
    return _shots(cells, [], ["phone-1", "phone-2"], camera)


def full_set(camera: str = "locked") -> list[Shot]:
    """Part A of the validation plan: 393 photos."""

    phones = ["phone-1", "phone-2", "phone-3"]
    samples = [*(f"soil-{i}" for i in range(1, 7)), "grey-card"]
    cells = [(p, s, light, MAIN_CARD) for p in phones for light in (SUN, *DIFFUSE) for s in samples]
    cells += [("phone-1", s, "open-shade", card) for card in ("a6-2", "node") for s in samples]
    return _shots(cells, list(RULES), phones, camera)


def _shots(
    cells: Iterable[tuple[str, str, str, str]],
    rules: Sequence[str],
    phones: Sequence[str],
    camera: str,
) -> list[Shot]:
    rows = [(*cell, KEPT, i) for cell in cells for i in range(1, REPEATS + 1)]
    rows += [
        ("phone-1", "soil-1", "open-shade", MAIN_CARD, rule, i)
        for rule in rules
        for i in range(1, REPEATS + 1)
    ]
    rows += [(phone, "soil-1", "indoor-lamp", "none", KEPT, 1) for phone in phones]
    return [
        Shot(f"{number:03d}.jpg", phone, sample, light, card, rule, repeat, camera)
        for number, (phone, sample, light, card, rule, repeat) in enumerate(rows, start=1)
    ]


def private_folder(path: Path) -> Path:
    folder = path.expanduser().resolve()
    if any((parent / ".git").exists() for parent in (folder, *folder.parents)):
        raise ValueError("keep the bench folder outside any git repository: its photos are private")
    return folder


def write_plan(folder: Path, shots: Sequence[Shot]) -> Path:
    for phone in {shot.phone for shot in shots}:
        (folder / phone).mkdir(parents=True, exist_ok=True)
    sheet = folder / "shots.csv"
    with sheet.open("x", encoding="utf-8", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(COLUMNS)
        writer.writerows([getattr(shot, name) for name in COLUMNS] for shot in shots)
    return sheet


def read_sheet(sheet: Path) -> list[Shot]:
    with sheet.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        if set(COLUMNS) - set(reader.fieldnames or ()):
            raise ValueError(f"shots.csv needs the columns {', '.join(COLUMNS)}")
        shots = []
        for line, row in enumerate(reader, start=2):
            value = {name: (row[name] or "").strip() for name in COLUMNS}
            allowed = {
                "camera": CAMERAS,
                "card": CARDS,
                "light": (*DIFFUSE, SUN),
                "rule": (KEPT, *RULES),
            }
            for name, choices in allowed.items():
                if value[name] not in choices:
                    raise ValueError(f"shots.csv line {line}: {name} must be one of {[*choices]}")
            if not all(value.values()) or not value["repeat"].isdigit():
                raise ValueError(f"shots.csv line {line}: every column needs a value")
            # These two reach the report, so they cannot be free text.
            if not re.fullmatch(r"phone-\d+", value["phone"]):
                raise ValueError(f"shots.csv line {line}: phone must look like phone-1")
            if not re.fullmatch(r"soil-\d+|grey-card", value["sample"]):
                raise ValueError(f"shots.csv line {line}: sample must look like soil-1")
            if Path(value["photo"]).name != value["photo"]:
                raise ValueError(f"shots.csv line {line}: photo must be a plain file name")
            shots.append(Shot(**{**value, "repeat": int(value["repeat"])}))  # type: ignore[arg-type]
    names = [shot.photo for shot in shots]
    if len(set(names)) != len(names):
        raise ValueError("shots.csv names a photo twice")
    return shots


def collect(folder: Path) -> int:
    """Copy each phone's photos to their names on the sheet, in the order they were taken."""

    copies: list[tuple[Path, Path]] = []
    shots = read_sheet(folder / "shots.csv")
    for phone in sorted({shot.phone for shot in shots}):
        source = folder / phone
        if not source.is_dir():
            raise ValueError(f"put the photos from {phone} in a folder named {phone}")
        files = [path for path in source.iterdir() if not path.name.startswith(".")]
        odd = [path.name for path in files if path.suffix.lower() not in (".jpg", ".jpeg")]
        if odd:
            raise ValueError(f"{phone}/{odd[0]} is not a JPEG. Set the phone to save JPEG")
        files = _in_order(files)
        wanted = [shot for shot in shots if shot.phone == phone]
        if len(files) != len(wanted):
            raise ValueError(f"{phone} has {len(files)} photos but the sheet lists {len(wanted)}")
        copies += [(path, folder / shot.photo) for path, shot in zip(files, wanted, strict=True)]
    taken = [target.name for _, target in copies if target.exists()]
    if taken:
        raise ValueError(f"{taken[0]} is already there")
    for path, target in copies:
        shutil.copyfile(path, target)
    return len(copies)


def _taken(path: Path) -> str | None:
    """The camera's own time, to the fraction of a second. Read to sort by and then forgotten."""

    try:
        with Image.open(path) as image:
            fields = image.getexif().get_ifd(ExifTags.IFD.Exif)
    except (OSError, ValueError):
        return None
    taken = fields.get(ExifTags.Base.DateTimeOriginal)
    fraction = str(fields.get(ExifTags.Base.SubsecTimeOriginal) or "0").strip("\x00 ")
    return f"{taken}.{fraction}" if taken else None


def _in_order(files: Sequence[Path]) -> list[Path]:
    """By time taken when every photo carries one, else by name with numbers compared as numbers.

    Names alone mislead when a counter restarts or a phone adds a letter to some of them."""

    def by_name(path: Path) -> list[int | str]:
        return [int(part) if part.isdigit() else part for part in _parts(path.name)]

    named = sorted(files, key=by_name)
    times = {path: _taken(path) for path in named}
    return sorted(named, key=lambda path: times[path] or "") if all(times.values()) else named


def _parts(name: str) -> list[str]:
    # IMG_2 comes before IMG_10. The split always alternates text and digits, so keys compare.
    return re.split(r"(\d+)", name.lower())


def soil_square(outline: np.ndarray, edition: str, shape: Sequence[int]) -> np.ndarray | None:
    """Corners of the soil square in the photo, or None when any part lies outside it."""

    design = a6 if edition == "a6" else node
    width, height = design.CARD_WIDTH_MM, design.CARD_HEIGHT_MM
    card = np.array([[0, 0], [width, 0], [width, height], [0, height]], dtype=np.float32)
    plane = cv2.getPerspectiveTransform(card, outline.astype(np.float32))
    x, y, half = width + SOIL_OFFSET_MM, height / 2, SOIL_SIDE_MM / 2
    square = np.array(
        [[[x - half, y - half], [x + half, y - half], [x + half, y + half], [x - half, y + half]]],
        dtype=np.float32,
    )
    corners = np.asarray(cv2.perspectiveTransform(square, plane)[0], dtype=np.float64)
    limit = (shape[1] - 1, shape[0] - 1)
    inside = np.isfinite(corners).all() and (corners >= 0).all() and (corners <= limit).all()
    if not inside or cv2.contourArea(corners.astype(np.float32)) < MIN_SOIL_PIXELS:
        return None
    return corners


def _correction(record: dict[str, object]) -> Correction:
    def rows(name: str) -> tuple[tuple[float, float, float], ...] | None:
        value = record[name]
        return tuple(tuple(row) for row in value) if isinstance(value, list) else None

    return Correction(
        rows("tone_seen"),
        rows("tone_want"),
        rows("matrix") or (),
        float(str(record["residual_delta_e"])),
    )


def measure(raw: bytes, shot: Shot) -> tuple[Reading, str, np.ndarray]:
    """One photo's reading, its private digest, and a private preview of what was read."""

    result = evaluate_photo_with_cards(raw, accuracy_m=None)
    record = result.card_color_correction
    digest = calibration_digest(record)
    second = evaluate_photo_with_cards(raw, accuracy_m=None).card_color_correction
    image = cv2.imdecode(np.frombuffer(result.sanitized_jpeg, np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("photo is not a decodable image")
    cards = find_cards(image)
    preview = image.copy()
    height = image.shape[0]
    label = f"{shot.phone} {shot.sample} {shot.light} card:{shot.card} {shot.rule}"
    for colour, weight in (((0, 0, 0), 5), ((255, 255, 255), 2)):
        thickness = max(1, weight * height // 1000)
        origin = (height // 50, height // 25)
        font = cv2.FONT_HERSHEY_SIMPLEX
        cv2.putText(preview, label, origin, font, height / 900, colour, thickness)
    outcome = "read" if record else "refused" if cards.outlines else "not-found"
    reading = Reading(shot, outcome, repeatable=calibration_digest(second) == digest)
    # A different card from the one on the sheet means the sheet and the photos are out of step.
    if record and cards.reading and cards.reading.edition != CARDS[shot.card]:
        raise ValueError(f"the sheet says card '{shot.card}' but the photo shows another card")
    judge = read_judge_card(image)
    reading.judge_before = judge
    if not record or cards.read_outline is None or cards.reading is None:
        return reading, digest, preview
    residual = record["residual_delta_e"]
    reading.residual = float(str(residual)) if residual is not None else None
    square = soil_square(cards.read_outline, cards.reading.edition, image.shape)
    line = max(2, max(image.shape) // 500)
    cv2.polylines(preview, [np.round(cards.read_outline).astype(np.int32)], True, (0, 200, 0), line)
    if square is not None:
        points = np.round(square).astype(np.int32)
        cv2.polylines(preview, [points], True, (0, 0, 255), line)
        mask = np.zeros(image.shape[:2], np.uint8)
        cv2.fillConvexPoly(mask, points, 1)
        soil = np.median(image[mask.astype(bool)], axis=0)[::-1]
        reading.before = srgb_to_lab(soil)
    if record["normalised"]:
        reading.normalised = True
        correction = _correction(record)
        if square is not None:
            reading.after = srgb_to_lab(np.clip(apply(correction, soil), 0, 255))
        for name, value in (judge or {}).items():
            corrected = apply(correction, np.array(value, dtype=np.float64))
            reading.judge_after[name] = np.clip(corrected, 0, 255)
    return reading, digest, preview


def _summary(values: Sequence[float]) -> dict[str, float | int | None]:
    return {
        "count": len(values),
        "median": round(float(np.median(values)), 2) if values else None,
        "p90": round(float(np.quantile(values, 0.9)), 2) if values else None,
    }


def _distance(first: Lab, second: Lab) -> float:
    return float(np.linalg.norm(first - second))


def _usable(readings: Iterable[Reading]) -> list[Reading]:
    # Before and after are always compared on the same photos.
    return [r for r in readings if r.before is not None and r.after is not None]


def _means(
    readings: Iterable[Reading], key: Callable[[Shot], tuple[str, ...]]
) -> dict[tuple[str, ...], tuple[Lab, Lab]]:
    groups: dict[tuple[str, ...], list[Reading]] = defaultdict(list)
    for reading in _usable(readings):
        groups[key(reading.shot)].append(reading)
    return {
        name: (
            np.mean([r.before for r in group if r.before is not None], axis=0),
            np.mean([r.after for r in group if r.after is not None], axis=0),
        )
        for name, group in groups.items()
    }


def _between(
    means: dict[tuple[str, ...], tuple[Lab, Lab]],
    vary: int,
    allowed: Callable[[str, str], bool] = lambda _a, _b: True,
) -> dict[str, dict[str, float | int | None]]:
    """Mean pairwise difference between groups that differ only in the part numbered ``vary``.

    One value for each combination of the other parts, so one soil on many phones counts once."""

    pairs: dict[tuple[str, ...], list[tuple[float, float]]] = defaultdict(list)
    for (name_a, a), (name_b, b) in combinations(sorted(means.items()), 2):
        rest_a = name_a[:vary] + name_a[vary + 1 :]
        if rest_a == name_b[:vary] + name_b[vary + 1 :] and allowed(name_a[vary], name_b[vary]):
            pairs[rest_a].append((_distance(a[0], b[0]), _distance(a[1], b[1])))
    before, after = (
        [float(np.mean([pair[side] for pair in found])) for found in pairs.values()]
        for side in (0, 1)
    )
    return {"before": _summary(before), "after": _summary(after)}


def _share(part: int, whole: int) -> float | None:
    return round(part / whole, 3) if whole else None


def _judge(readings: Iterable[Reading], reference: dict[str, Rgb]) -> dict[str, object]:
    before: dict[str, list[float]] = defaultdict(list)
    after: dict[str, list[float]] = defaultdict(list)
    for reading in readings:
        for name, corrected in reading.judge_after.items():
            want = srgb_to_lab(np.array(reference[name]))
            seen = (reading.judge_before or {})[name]
            before[name].append(_distance(srgb_to_lab(np.array(seen)), want))
            after[name].append(_distance(srgb_to_lab(corrected), want))
    return {
        "before": _summary([value for values in before.values() for value in values]),
        "after": _summary([value for values in after.values() for value in values]),
        "per_patch_after": {name: _summary(values) for name, values in after.items()},
    }


def score(readings: Sequence[Reading], reference: dict[str, Rgb] | None) -> dict[str, object]:
    kept = [r for r in readings if r.shot.rule == KEPT and r.shot.card != "none"]
    main = [r for r in kept if r.shot.card == MAIN_CARD]

    detection = []
    groups: dict[tuple[str, str, str], list[Reading]] = defaultdict(list)
    for reading in kept:
        groups[(reading.shot.card, reading.shot.phone, reading.shot.light)].append(reading)
    for (card, phone, light), group in sorted(groups.items()):
        residuals = [r.residual for r in group if r.residual is not None]
        detection.append(
            {
                "card": card,
                "phone": phone,
                "light": light,
                "photos": len(group),
                "read": sum(r.outcome == "read" for r in group),
                "refused": sum(r.outcome == "refused" for r in group),
                "not_found": sum(r.outcome == "not-found" for r in group),
                "normalised": sum(r.normalised for r in group),
                "residual": _summary(residuals),
            }
        )

    spread_before: list[float] = []
    spread_after: list[float] = []
    cells: dict[tuple[str, ...], list[Reading]] = defaultdict(list)
    for reading in _usable(kept):
        shot = reading.shot
        cells[(shot.phone, shot.sample, shot.light, shot.card)].append(reading)
    for group in cells.values():
        if len(group) < 2:
            continue
        for spread, values in (
            (spread_before, [r.before for r in group if r.before is not None]),
            (spread_after, [r.after for r in group if r.after is not None]),
        ):
            centre = np.mean(values, axis=0)
            spread.append(float(np.mean([_distance(value, centre) for value in values])))

    by_cell = _means(main, lambda s: (s.phone, s.sample, s.light))
    diffuse = {name: value for name, value in by_cell.items() if name[2] in DIFFUSE}
    sunlit = {name: value for name, value in by_cell.items() if name[2] == SUN}
    across_phones = _between(diffuse, 0)
    across_phones_sun = _between(sunlit, 0)
    across_light = _between(diffuse, 2)
    sun_to_diffuse = _between(by_cell, 2, lambda a, b: SUN in (a, b))
    prints = _between(_means(kept, lambda s: (s.phone, s.sample, s.light, s.card)), 3)

    rules = {}
    for rule in sorted({r.shot.rule for r in readings} - {KEPT}):
        broken = [r for r in readings if r.shot.rule == rule]
        shifts = [
            _distance(r.after, by_cell[(r.shot.phone, r.shot.sample, r.shot.light)][1])
            for r in _usable(broken)
            if r.after is not None and (r.shot.phone, r.shot.sample, r.shot.light) in by_cell
        ]
        rules[rule] = {
            "photos": len(broken),
            "read": sum(r.outcome == "read" for r in broken),
            "normalised": sum(r.normalised for r in broken),
            "shift_from_kept": _summary(shifts),
            "judge_after": _judge(broken, reference)["after"] if reference else None,
        }

    no_card = [r for r in readings if r.shot.card == "none"]
    diffuse_photos = [r for r in main if r.shot.light in DIFFUSE]
    phones_for: dict[tuple[str, str], set[str]] = defaultdict(set)
    repeats_for: dict[tuple[str, ...], int] = defaultdict(int)
    for reading in kept:
        shot = reading.shot
        repeats_for[(shot.phone, shot.sample, shot.light, shot.card)] += 1
        if shot.card == MAIN_CARD and shot.light in DIFFUSE:
            phones_for[(shot.sample, shot.light)].add(shot.phone)
    planned = (
        sum(count > 1 for count in repeats_for.values()),
        sum(len(phones) > 1 for phones in phones_for.values()),
    )
    repeatability = {"before": _summary(spread_before), "after": _summary(spread_after)}
    return {
        "bench_version": BENCH_VERSION,
        "photos": len(readings),
        "observation": "rgb_photo",
        "colour_difference": "CIE76, CIELAB D65",
        "detection_and_fit": detection,
        "no_card_photos": {
            "photos": len(no_card),
            "uncalibrated": sum(r.outcome != "read" for r in no_card),
        },
        "photos_with_card": len(kept),
        "photos_with_soil_colour": len(_usable(kept)),
        "camera": sorted({r.shot.camera for r in readings}),
        "repeatability": repeatability,
        "across_phones": across_phones,
        "across_phones_direct_sun": across_phones_sun,
        "across_diffuse_light": across_light,
        "direct_sun_against_diffuse": sun_to_diffuse,
        "judge_card": _judge(main, reference) if reference else None,
        "between_prints": prints,
        "broken_rules": rules,
        "same_result_twice": all(r.repeatable for r in readings),
        "targets": _targets(repeatability, across_phones, diffuse_photos, planned),
    }


def _verdict(met: bool, compared: int, planned: int) -> dict[str, object]:
    enough = compared >= MIN_GROUPS and compared >= MIN_COVERAGE * planned
    return {
        "verdict": ("met" if met else "not met") if enough else "not enough data",
        "compared": compared,
        "planned": planned,
    }


def _targets(
    repeatability: dict[str, dict[str, float | int | None]],
    across: dict[str, dict[str, float | int | None]],
    diffuse: Sequence[Reading],
    planned: tuple[int, int],
) -> dict[str, dict[str, object]]:
    before, after = across["before"]["median"], across["after"]["median"]
    spread = repeatability["after"]["median"]
    read = sum(r.outcome == "read" for r in diffuse)
    return {
        "across phones: median at most 5 and at most half of before": _verdict(
            before is not None and after is not None and after <= 5 and after <= before / 2,
            int(across["after"]["count"] or 0),
            planned[1],
        ),
        "repeatability: median at most 2": _verdict(
            spread is not None and spread <= 2,
            int(repeatability["after"]["count"] or 0),
            planned[0],
        ),
        "diffuse light: at least 90 % of photos read": _verdict(
            (_share(read, len(diffuse)) or 0) >= 0.9, len(diffuse), len(diffuse)
        ),
    }


def markdown(report: dict[str, object]) -> str:
    def row(name: str, value: object) -> str:
        cells = []
        for part in ("before", "after"):
            data = value[part] if isinstance(value, dict) else {}
            shown = [data.get("median"), data.get("p90")]
            cells += ["–" if item is None else f"{item:.2f}" for item in shown]
        count = value["after"]["count"] if isinstance(value, dict) else 0
        return f"| {name} | {count} | {' | '.join(cells)} |"

    targets = report["targets"]
    rows = report["detection_and_fit"]
    rules = report["broken_rules"]
    assert isinstance(targets, dict) and isinstance(rows, list)  # noqa: S101 - narrows types
    assert isinstance(rules, dict)  # noqa: S101 - narrows types
    lines = [
        "# Bench test report",
        "",
        f"{report['photos']} photos. Colour differences are CIE76. Smaller is better.",
        f"Soil colour could be normalised in {report['photos_with_soil_colour']} of "
        f"{report['photos_with_card']} photos with a card. The others are left out of both "
        "the before and the after figures.",
        *(
            ["Some or all photos used automatic camera settings, not the standard procedure."]
            if report["camera"] != ["locked"]
            else []
        ),
        "A photograph is an RGB observation. No soil property is estimated.",
        "",
        "## Targets set before the test",
        "",
        *(
            f"- {name}: **{item['verdict']}** ({item['compared']} of {item['planned']} compared)"
            for name, item in targets.items()
        ),
        "- direct sun and broken rules are worse or refused: **judge from the tables**",
        "",
        "## Soil colour differences, before and after normalisation",
        "",
        "| Score | Count | Before, median | Before, 90th | After, median | After, 90th |",
        "| --- | --- | --- | --- | --- | --- |",
        row("Same phone, light and sample", report["repeatability"]),
        row("Between phones, diffuse light", report["across_phones"]),
        row("Between phones, direct sun", report["across_phones_direct_sun"]),
        row("Between diffuse lights", report["across_diffuse_light"]),
        row("Direct sun against diffuse", report["direct_sun_against_diffuse"]),
        row("Between card prints", report["between_prints"]),
        row("Judge card against its maker's values", report["judge_card"]),
        "",
        "## Finding and reading the card",
        "",
        "| Card | Phone | Light | Photos | Read | Refused | Not found | Normalised |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
        *(
            "| "
            + " | ".join(
                str(item[key])
                for key in (
                    *("card", "phone", "light", "photos"),
                    *("read", "refused", "not_found", "normalised"),
                )
            )
            + " |"
            for item in rows
        ),
    ]
    if rules:
        lines += [
            "",
            "## Broken rules",
            "",
            "| Rule | Photos | Read | Normalised | Shift from the kept rule, median |",
            "| --- | --- | --- | --- | --- |",
            *(
                f"| {name} | {item['photos']} | {item['read']} | {item['normalised']} | "
                f"{'–' if item['shift_from_kept']['median'] is None else item['shift_from_kept']['median']} |"  # noqa: E501
                for name, item in rules.items()
            ),
        ]
    return "\n".join(lines) + "\n"


def run_score(folder: Path, reference: dict[str, Rgb] | None) -> dict[str, object]:
    shots = read_sheet(folder / "shots.csv")
    missing = [shot.photo for shot in shots if not (folder / shot.photo).is_file()]
    if missing:
        raise ValueError(f"{len(missing)} photos on the sheet are missing, first {missing[0]}")
    previews = folder / "previews"
    previews.mkdir(exist_ok=True)
    readings, private = [], []
    for shot in shots:
        try:
            reading, digest, preview = measure((folder / shot.photo).read_bytes(), shot)
        except OSError as error:
            raise ValueError(f"{shot.photo} could not be opened. Is it a JPEG photo?") from error
        except ValueError as error:
            raise ValueError(f"{shot.photo}: {error}") from error
        readings.append(reading)
        private.append([shot.photo, reading.outcome, reading.normalised, digest])
        scale = min(1.0, 1200 / max(preview.shape[:2]))
        cv2.imwrite(
            str(previews / f"{Path(shot.photo).stem}.jpg"),
            cv2.resize(preview, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA),
        )
    report = score(readings, reference)
    with (folder / "private-per-photo.csv").open("w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(["photo", "outcome", "normalised", "digest"])
        writer.writerows(private)
    (folder / "report.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    (folder / "report.md").write_text(markdown(report), encoding="utf-8")
    return report


def main(arguments: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Plan and score the reference-card bench test")
    commands = parser.add_subparsers(dest="command", required=True)
    plan = commands.add_parser("plan", help="write the shot list")
    plan.add_argument("folder", type=Path)
    plan.add_argument("--set", choices=("small", "full"), default="small")
    plan.add_argument("--camera", choices=CAMERAS, help="were white balance and exposure locked")
    collecting = commands.add_parser("collect", help="name the photos in the order taken")
    collecting.add_argument("folder", type=Path)
    scoring = commands.add_parser("score", help="score the photos on the shot list")
    scoring.add_argument("folder", type=Path)
    scoring.add_argument("--judge-reference", type=Path, help="CSV of the maker's patch values")
    options = parser.parse_args(arguments)
    try:
        folder = private_folder(options.folder)
        if options.command == "plan":
            build = small_set if options.set == "small" else full_set
            shots = build(options.camera) if options.camera else build()
            print(f"{len(shots)} photos to take, listed in {write_plan(folder, shots)}")
            return
        if options.command == "collect":
            print(f"{collect(folder)} photos named. Next: score")
            return
        reference = load_reference(options.judge_reference) if options.judge_reference else None
        run_score(folder, reference)
    except (ValueError, FileNotFoundError, FileExistsError) as error:
        raise SystemExit(f"bench test: {error}") from error
    print((folder / "report.md").read_text(encoding="utf-8"))
    print(f"Look through {folder / 'previews'}: the red square must be on soil in every photo.")


if __name__ == "__main__":
    main()
