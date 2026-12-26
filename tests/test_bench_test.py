"""WP-COLLECT-7. Every photograph here is drawn by the test; none was taken with a phone."""

from __future__ import annotations

import csv
import io
import json
from pathlib import Path

import cv2
import numpy as np
import pytest
from PIL import Image

from card.design import CARD_HEIGHT_MM, CARD_WIDTH_MM
from card.fixtures import SCALE, canonical_card
from pipeline import bench_test as bench
from pipeline.colour_correction import srgb_to_lab
from pipeline.judge_card import PATCH_NAMES, load_reference, read_judge_card

# Invented 24-patch values: the right hue order, and nobody's published reference.
JUDGE = dict(
    zip(
        PATCH_NAMES,
        [
            *((112, 80, 66), (196, 148, 128), (92, 120, 156), (90, 108, 66), (130, 126, 176)),
            *((100, 190, 170), (218, 124, 48), (72, 90, 166), (194, 84, 96), (92, 60, 106)),
            *((160, 188, 66), (224, 162, 48), (42, 62, 148), (70, 148, 74), (174, 52, 60)),
            *((232, 198, 34), (188, 86, 148), (10, 134, 162), (242, 242, 240), (200, 200, 200)),
            *((160, 160, 160), (120, 120, 120), (84, 84, 84), (50, 50, 50)),
        ],
        strict=True,
    )
)
SOILS = {"soil-1": (96, 74, 56), "soil-2": (150, 118, 88), "soil-3": (128, 70, 48)}
PHONES = {
    "phone-1": (np.array([[0.90, 0.06, 0.02], [0.03, 0.94, 0.02], [0.02, 0.05, 0.84]]), 0.92),
    "phone-2": (np.array([[0.82, 0.04, 0.05], [0.05, 0.86, 0.05], [0.04, 0.02, 0.95]]), 1.12),
}
LIGHTS = {
    "open-shade": (0.94, 0.98, 1.0),
    "indoor-lamp": (1.0, 0.94, 0.82),
    "direct-sun": (1.0, 0.99, 0.94),
}
WIDTH_MM, HEIGHT_MM, PX = 330, 230, 5


def judge_card() -> np.ndarray:
    card = np.full((290, 430, 3), 25, np.uint8)
    for index, rgb in enumerate(JUDGE.values()):
        y, x = 12 + (index // 6) * 68, 14 + (index % 6) * 68
        card[y : y + 58, x : x + 58] = rgb[::-1]
    return card


def scene(sample: str, *, card: bool = True, judge: bool = True) -> np.ndarray:
    """The bench seen square-on, bright green off the tray so that a misplaced square shows."""

    image = np.zeros((HEIGHT_MM * PX, WIDTH_MM * PX, 3), np.uint8)
    image[:] = (90, 200, 110)
    right = 20 + CARD_WIDTH_MM
    if card:
        size = (round(CARD_WIDTH_MM * PX), round(CARD_HEIGHT_MM * PX))
        small = cv2.resize(canonical_card(), size, interpolation=cv2.INTER_AREA)
        image[15 * PX : 15 * PX + size[1], 20 * PX : 20 * PX + size[0]] = small
    x = round((right + bench.SOIL_OFFSET_MM - 25) * PX)
    y = round((15 + CARD_HEIGHT_MM / 2 - 25) * PX)
    image[y : y + 50 * PX, x : x + 50 * PX] = SOILS[sample][::-1]
    if judge:
        drawn = judge_card()
        image[820 : 820 + 290, 1000 : 1000 + 430] = drawn
    assert SCALE == 10
    return image


def photograph(shot: bench.Shot, *, judge: bool = True) -> bytes:
    generator = np.random.default_rng(int(Path(shot.photo).stem))
    source = scene(shot.sample, card=shot.card != "none", judge=judge)
    height, width = source.shape[:2]
    corners = np.array([[0, 0], [width, 0], [width, height], [0, height]], np.float32)
    seen = corners * 0.9 + (90, 60) + generator.normal(0, 8, (4, 2)).astype(np.float32)
    warp = cv2.getPerspectiveTransform(corners, seen.astype(np.float32))
    image = cv2.warpPerspective(source, warp, (width, height), borderValue=(90, 200, 110))
    matrix, gamma = PHONES[shot.phone]
    rgb = (image[..., ::-1] / 255.0) ** gamma @ matrix.T * np.array(LIGHTS[shot.light])
    rgb = np.clip(rgb * 255 + generator.normal(0, 2, rgb.shape), 0, 255).astype(np.uint8)
    output = io.BytesIO()
    Image.fromarray(rgb).save(output, format="JPEG", quality=93)
    return output.getvalue()


def reference_file(path: Path) -> Path:
    with path.open("w", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(["patch", "r", "g", "b"])
        writer.writerows([name, *rgb] for name, rgb in JUDGE.items())
    return path


def shot(**changes: object) -> bench.Shot:
    values = {
        **{"photo": "001.jpg", "phone": "phone-1", "sample": "soil-1", "light": "open-shade"},
        **{"card": "a6-1", "rule": bench.KEPT, "repeat": 1},
        **changes,
    }
    return bench.Shot(**values)  # type: ignore[arg-type]


def test_plans_match_the_validation_plan(tmp_path: Path) -> None:
    small, full = bench.small_set(), bench.full_set()
    assert len(small) == 44
    assert len(full) == 315 + 42 + 3 + 33
    assert {s.rule for s in full} == {bench.KEPT, *bench.RULES}
    sheet = bench.write_plan(tmp_path / "bench", small)
    assert bench.read_sheet(sheet) == small
    with pytest.raises(FileExistsError):
        bench.write_plan(tmp_path / "bench", small)


@pytest.mark.parametrize("command", ["plan", "score"])
def test_the_repository_is_refused_as_a_bench_folder(command: str) -> None:
    with pytest.raises(SystemExit, match="outside the repository"):
        bench.main([command, str(bench.REPOSITORY / "bench")])
    assert not (bench.REPOSITORY / "bench").exists()


def test_small_set_end_to_end(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    folder = tmp_path / "private-place-name"
    bench.main(["plan", str(folder)])
    taken = {"phone-1": 98, "phone-2": 7}
    for planned in bench.read_sheet(folder / "shots.csv"):
        (folder / planned.phone).mkdir(exist_ok=True)
        # The numbers pass 99 and 9, where sorting names as text would shuffle the photos.
        name = f"IMG_{taken[planned.phone]}.JPG"
        taken[planned.phone] += 1
        (folder / planned.phone / name).write_bytes(photograph(planned))
    bench.main(["collect", str(folder)])
    reference = reference_file(tmp_path / "reference.csv")
    bench.main(["score", str(folder), "--judge-reference", str(reference)])
    assert "previews" in capsys.readouterr().out
    report = json.loads((folder / "report.json").read_text())

    assert report["photos"] == 44
    assert report["photos_with_soil_colour"] == 42
    assert report["no_card_photos"] == {"photos": 2, "uncalibrated": 2}
    assert report["same_result_twice"] is True
    phones = report["across_phones"]
    # 3 soils in 2 diffuse lights, one pair of phones.
    assert phones["before"]["count"] == phones["after"]["count"] == 6
    assert phones["before"]["median"] > 5
    assert phones["after"]["median"] < phones["before"]["median"] / 2
    assert report["across_phones_direct_sun"]["after"]["count"] == 1
    assert report["across_diffuse_light"]["after"]["count"] == 6
    assert report["repeatability"]["after"]["count"] == 14
    judge = report["judge_card"]
    assert judge["after"]["median"] < judge["before"]["median"]
    assert set(judge["per_patch_after"]) == set(PATCH_NAMES)
    assert list(report["targets"].values())[:3] == ["met", "met", "met"]

    shared = (folder / "report.json").read_text() + (folder / "report.md").read_text()
    for private in (".jpg", "private-place-name", "digest"):
        assert private not in shared
    assert len(list((folder / "previews").glob("*.jpg"))) == 44


def test_soil_is_read_from_the_tray_and_nowhere_else() -> None:
    reading, _, _ = bench.measure(photograph(shot(), judge=False), shot())
    matrix, gamma = PHONES["phone-1"]
    seen = (np.array(SOILS["soil-1"]) / 255) ** gamma @ matrix.T * LIGHTS["open-shade"] * 255
    assert reading.before is not None and reading.after is not None
    assert np.linalg.norm(reading.before - srgb_to_lab(seen)) < 2
    assert np.linalg.norm(reading.after - srgb_to_lab(np.array(SOILS["soil-1"]))) < 6
    assert reading.judge_before is None


def test_a_soil_square_outside_the_photo_gives_no_colour() -> None:
    width, height = CARD_WIDTH_MM * 5, CARD_HEIGHT_MM * 5
    outline = np.array([[0, 0], [width, 0], [width, height], [0, height]], np.float32)
    assert bench.soil_square(outline, "a6", (800, 1200)) is not None
    assert bench.soil_square(outline, "a6", (800, 900)) is None
    assert bench.soil_square(outline / 20, "a6", (800, 1200)) is None


def test_a_photo_that_does_not_match_the_sheet_is_refused() -> None:
    wrong = shot(card="none")
    with pytest.raises(ValueError, match="another card"):
        bench.measure(photograph(shot()), wrong)


def made(name: str, before: float, after: float, **changes: object) -> bench.Reading:
    lab = np.array([1.0, 0.0, 0.0])
    return bench.Reading(shot(photo=name, **changes), "read", True, 1.0, lab * before, lab * after)


def test_scores_are_the_ones_the_plan_defines() -> None:
    readings = [
        made("1", 50, 40),
        made("2", 54, 42, repeat=2),
        made("3", 62, 44, phone="phone-2"),
        made("4", 60, 41, light="overcast"),
        made("5", 80, 61, light="direct-sun"),
        made("6", 52, 48, card="a6-2"),
        made("7", 52, 51, rule="flash-on"),
        bench.Reading(shot(photo="8", light="overcast", repeat=2), "refused"),
        bench.Reading(shot(photo="9", card="none"), "not-found"),
    ]
    report = json.loads(json.dumps(bench.score(readings, None)))
    assert report["repeatability"]["before"]["median"] == 2
    assert report["repeatability"]["after"]["median"] == 1
    assert report["across_phones"]["before"]["median"] == 10
    assert report["across_phones"]["after"]["median"] == 3
    # Open shade against overcast; direct sun is kept apart.
    assert report["across_diffuse_light"]["after"] == {"count": 1, "median": 0.0, "p90": 0.0}
    assert report["direct_sun_against_diffuse"]["after"]["median"] == 20
    assert report["between_prints"]["after"]["median"] == 7
    assert report["broken_rules"]["flash-on"]["shift_from_kept"]["median"] == 10
    assert report["judge_card"] is None
    refused = [row for row in report["detection_and_fit"] if row["light"] == "overcast"][0]
    assert (refused["photos"], refused["read"], refused["refused"]) == (2, 1, 1)
    # One pair of phones is not evidence, however good it looks.
    assert list(report["targets"].values())[:2] == ["not enough data", "not enough data"]
    # 4 of 5 diffuse photos were read.
    assert list(report["targets"].values())[2] == "not met"


def test_a_poor_result_is_reported_as_not_met() -> None:
    readings = []
    for sample in range(4):
        for number, phone in enumerate(("phone-1", "phone-2")):
            for repeat in range(2):
                readings.append(
                    made(
                        f"{sample}{number}{repeat}",
                        50 + 8 * number,
                        50 + 6 * number + 5 * repeat,
                        phone=phone,
                        sample=f"soil-{sample}",
                        repeat=repeat,
                    )
                )
    verdicts = list(bench.score(readings, None)["targets"].values())  # type: ignore[attr-defined]
    assert verdicts[:3] == ["not met", "not met", "met"]


@pytest.mark.parametrize(
    ("column", "value", "message"),
    [
        ("card", "mystery", "card must be one of"),
        ("light", "disco", "light must be one of"),
        ("photo", "../secret.jpg", "plain file name"),
        ("photo", "002.jpg", "twice"),
        ("repeat", "", "needs a value"),
    ],
)
def test_a_bad_sheet_is_refused(tmp_path: Path, column: str, value: str, message: str) -> None:
    sheet = bench.write_plan(tmp_path, bench.small_set())
    rows = list(csv.reader(sheet.open()))
    rows[1][rows[0].index(column)] = value
    with sheet.open("w", newline="") as output:
        csv.writer(output).writerows(rows)
    with pytest.raises(ValueError, match=message):
        bench.read_sheet(sheet)


def test_missing_and_unreadable_photos_stop_the_score(tmp_path: Path) -> None:
    bench.write_plan(tmp_path, bench.small_set())
    with pytest.raises(SystemExit, match="44 photos on the sheet are missing"):
        bench.main(["score", str(tmp_path)])
    for planned in bench.small_set():
        (tmp_path / planned.photo).write_bytes(b"not a photo")
    with pytest.raises(SystemExit, match="001.jpg.*JPEG"):
        bench.main(["score", str(tmp_path)])


@pytest.mark.parametrize("turn", [None, cv2.ROTATE_90_CLOCKWISE, cv2.ROTATE_180])
def test_judge_card_is_read_in_order_whichever_way_it_lies(turn: int | None) -> None:
    image = np.full((900, 1200, 3), 150, np.uint8)
    image[300:590, 380:810] = judge_card()
    patches = read_judge_card(image if turn is None else np.asarray(cv2.rotate(image, turn)))
    assert patches is not None
    for name, rgb in JUDGE.items():
        assert np.abs(np.array(patches[name]) - rgb).max() <= 2, name


def test_judge_card_is_refused_when_unclear() -> None:
    empty = np.full((900, 1200, 3), 150, np.uint8)
    assert read_judge_card(empty) is None
    two = np.full((900, 1200, 3), 150, np.uint8)
    two[100:390, 80:510] = two[500:790, 680:1110] = judge_card()
    assert read_judge_card(two) is None


def test_reference_values_must_be_complete(tmp_path: Path) -> None:
    path = reference_file(tmp_path / "reference.csv")
    assert load_reference(path) == JUDGE
    path.write_text("\n".join(path.read_text().splitlines()[:-1]))
    with pytest.raises(ValueError, match="once each"):
        load_reference(path)


def test_collect_refuses_anything_it_would_have_to_guess(tmp_path: Path) -> None:
    bench.write_plan(tmp_path, bench.small_set())
    with pytest.raises(ValueError, match="folder named phone-1"):
        bench.collect(tmp_path)
    for phone in ("phone-1", "phone-2"):
        (tmp_path / phone).mkdir()
        for number in range(22):
            (tmp_path / phone / f"{number}.jpg").write_bytes(b"x")
    (tmp_path / "phone-2" / "0.jpg").rename(tmp_path / "phone-2" / "0.heic")
    with pytest.raises(ValueError, match="not a JPEG"):
        bench.collect(tmp_path)
    (tmp_path / "phone-2" / "0.heic").unlink()
    with pytest.raises(ValueError, match="21 photos but the sheet lists 22"):
        bench.collect(tmp_path)
    assert not list(tmp_path.glob("*.jpg"))
    (tmp_path / "phone-2" / "0.jpg").write_bytes(b"x")
    assert bench.collect(tmp_path) == 44
    with pytest.raises(ValueError, match="already there"):
        bench.collect(tmp_path)
