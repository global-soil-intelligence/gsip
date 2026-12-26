"""WP-COLLECT-7. Every photograph here is drawn by the test; none was taken with a phone."""

from __future__ import annotations

import csv
import io
import json
from pathlib import Path
from typing import Any

import cv2
import numpy as np
import pytest
from PIL import ExifTags, Image

from card.design import CARD_HEIGHT_MM, CARD_WIDTH_MM
from card.fixtures import SCALE, canonical_card
from card.node_fixtures import canonical_node_card
from pipeline import bench_test as bench
from pipeline.colour_correction import srgb_to_lab
from pipeline.judge_card import PATCH_NAMES, _plausible, load_reference, read_judge_card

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
REPOSITORY = Path(__file__).resolve().parents[1]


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
    # Literal on purpose: the guide tells people to put a 10 cm tray 25 mm from the card.
    x = round((right + 75 - 25) * PX)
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
    with pytest.raises(SystemExit, match="outside any git repository"):
        bench.main([command, str(REPOSITORY / "bench")])
    assert not (REPOSITORY / "bench").exists()


def test_small_set_end_to_end(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    folder = tmp_path / "private-place-name"
    bench.main(["plan", str(folder)])
    taken = {"phone-1": 98, "phone-2": 7}
    for planned in bench.read_sheet(folder / "shots.csv"):
        # The numbers pass 99 and 9, where sorting names as text would shuffle the photos.
        name = f"IMG_{taken[planned.phone]}.JPG"
        taken[planned.phone] += 1
        (folder / planned.phone / name).write_bytes(photograph(planned))
    bench.main(["collect", str(folder)])
    reference = reference_file(tmp_path / "reference.csv")
    bench.main(["score", str(folder), "--judge-reference", str(reference)])
    printed = capsys.readouterr().out
    assert "previews" in printed and "automatic camera settings" in printed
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
    assert verdicts(report) == ["met", "met", "met"]
    assert [t["planned"] for t in report["targets"].values()] == [6, 14, 36]
    assert report["camera"] == ["automatic"]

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


def verdicts(report: dict[str, Any]) -> list[str]:
    return [target["verdict"] for target in report["targets"].values()]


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
    assert verdicts(report)[:2] == ["not enough data", "not enough data"]
    # 4 of 5 diffuse photos were read.
    assert verdicts(report)[2] == "not met"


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
    assert verdicts(bench.score(readings, None)) == ["not met", "not met", "met"]


@pytest.mark.parametrize(
    ("column", "value", "message"),
    [
        ("card", "mystery", "card must be one of"),
        ("light", "disco", "light must be one of"),
        ("photo", "../secret.jpg", "plain file name"),
        ("photo", "002.jpg", "twice"),
        ("repeat", "", "needs a value"),
        ("phone", "Ann's phone", "look like phone-1"),
        ("sample", "12 Main Street", "look like soil-1"),
        ("camera", "maybe", "camera must be one of"),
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
    with pytest.raises(SystemExit, match="001.jpg could not be opened"):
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
    (tmp_path / "phone-1").rmdir()
    with pytest.raises(ValueError, match="folder named phone-1"):
        bench.collect(tmp_path)
    for phone in ("phone-1", "phone-2"):
        (tmp_path / phone).mkdir(exist_ok=True)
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


def grid(
    after_step: float, *, samples: int = 4, before_step: float = 20, phones: int = 2
) -> list[bench.Reading]:
    """Every phone sees the soil a fixed distance from the last, before and after."""

    return [
        made(
            f"{sample}{phone}{repeat}",
            30 + before_step * phone,
            30 + after_step * phone,
            phone=f"phone-{phone}",
            sample=f"soil-{sample}",
            repeat=repeat,
        )
        for sample in range(samples)
        for phone in range(phones)
        for repeat in range(2)
    ]


@pytest.mark.parametrize(
    ("after", "before", "verdict"),
    [(5, 20, "met"), (5.1, 20, "not met"), (4, 8, "met"), (4.1, 8, "not met")],
)
def test_both_halves_of_the_across_phones_target_bind(
    after: float, before: float, verdict: str
) -> None:
    report = bench.score(grid(after, before_step=before), None)
    assert verdicts(report)[0] == verdict


def test_one_soil_on_many_phones_is_one_comparison() -> None:
    report: dict[str, Any] = bench.score(grid(1, samples=1, phones=4), None)
    # Pairs differ by 1, 1, 1, 2, 2 and 3; their mean is the soil's one value.
    assert report["across_phones"]["after"] == {"count": 1, "median": 1.67, "p90": 1.67}
    assert verdicts(report)[0] == "not enough data"
    assert verdicts(bench.score(grid(1, samples=2), None))[0] == "not enough data"
    assert verdicts(bench.score(grid(1, samples=3), None))[0] == "met"


def test_photos_that_failed_cannot_turn_a_result_into_met() -> None:
    readings = grid(1, samples=8)
    for reading in readings:
        if reading.shot.sample in ("soil-0", "soil-1", "soil-2", "soil-3"):
            reading.normalised, reading.after = False, None
    report: dict[str, Any] = bench.score(readings, None)
    assert verdicts(report)[:2] == ["not enough data", "not enough data"]
    first = next(iter(report["targets"].values()))
    assert (first["compared"], first["planned"]) == (4, 8)
    text = bench.markdown(report)
    assert "normalised in 16 of 32 photos" in text
    assert "(4 of 8 compared)" in text


def test_report_keeps_before_and_after_apart() -> None:
    lines = bench.markdown(bench.score(grid(3, before_step=17), None)).splitlines()
    row = next(line for line in lines if line.startswith("| Between phones, diffuse light"))
    assert row == "| Between phones, diffuse light | 4 | 17.00 | 17.00 | 3.00 | 3.00 |"
    assert "Before, median" in next(line for line in lines if line.startswith("| Score"))


def test_ninetieth_percentile_and_failures_are_reported() -> None:
    assert bench._summary([0, 0, 0, 0, 10]) == {"count": 5, "median": 0.0, "p90": 6.0}
    readings = grid(1)
    readings[0].repeatable = False
    readings.append(bench.Reading(shot(photo="x", card="none"), "read"))
    report = bench.score(readings, None)
    assert report["same_result_twice"] is False
    assert report["no_card_photos"] == {"photos": 1, "uncalibrated": 0}


def test_an_unstable_colour_record_is_noticed(monkeypatch: pytest.MonkeyPatch) -> None:
    answers = iter(["one", "two"])
    monkeypatch.setattr(bench, "calibration_digest", lambda _record: next(answers))
    assert bench.measure(photograph(shot()), shot())[0].repeatable is False


def test_a_link_into_a_repository_is_refused(tmp_path: Path) -> None:
    (tmp_path / "clone" / ".git").mkdir(parents=True)
    (tmp_path / "clone" / "inside").mkdir()
    (tmp_path / "link").symlink_to(tmp_path / "clone" / "inside")
    with pytest.raises(ValueError, match="git repository"):
        bench.private_folder(tmp_path / "link")


@pytest.mark.parametrize("quarter_turns", [0, 1, 2, 3])
def test_the_node_card_places_the_same_square(quarter_turns: int) -> None:
    # 85.6 x 53.98 mm at 10 px per mm, with the tray's middle 75 mm to the right of the card.
    image = np.full((1400, 2200, 3), (90, 200, 110), np.uint8)
    node = cv2.resize(canonical_node_card(), (856, 540), interpolation=cv2.INTER_AREA)
    image[400:940, 100:956] = node
    image[670 - 250 : 670 + 250, 1706 - 250 : 1706 + 250] = SOILS["soil-2"][::-1]
    output = io.BytesIO()
    turned = np.rot90(image, quarter_turns)[..., ::-1]
    Image.fromarray(np.ascontiguousarray(turned)).save(output, format="JPEG", quality=95)
    reading, _, _ = bench.measure(output.getvalue(), shot(card="node"))
    assert reading.before is not None
    assert np.linalg.norm(reading.before - srgb_to_lab(np.array(SOILS["soil-2"]))) < 1.5


def test_photos_are_filed_by_the_time_they_were_taken(tmp_path: Path) -> None:
    def save(name: str, second: int, fraction: str | None = None) -> Path:
        exif = Image.Exif()
        fields = exif.get_ifd(ExifTags.IFD.Exif)
        fields[ExifTags.Base.DateTimeOriginal] = f"2026:12:26 14:30:{second:02d}"
        if fraction:
            fields[ExifTags.Base.SubsecTimeOriginal] = fraction
        path = tmp_path / name
        Image.new("RGB", (8, 8)).save(path, exif=exif)
        return path

    # The counter restarted, and one phone added an E.
    taken = [
        save("IMG_9999.JPG", 1),
        save("IMG_0001.JPG", 2, "100"),
        save("IMG_E0002.JPG", 2, "500"),
    ]
    assert bench._in_order(sorted(taken)) == taken
    plain = tmp_path / "IMG_10.JPG"
    Image.new("RGB", (8, 8)).save(plain)
    # One photo without a time: fall back to names for all of them.
    assert bench._in_order([*taken, plain])[:2] == [taken[1], plain]


def test_the_judge_reader_checks_what_it_was_given() -> None:
    assert _plausible(JUDGE)
    neutrals = PATCH_NAMES[18:]
    upside_down = {**JUDGE, **dict(zip(neutrals, [JUDGE[n] for n in neutrals[::-1]], strict=True))}
    assert not _plausible(upside_down)
    assert not _plausible({**JUDGE, "red": JUDGE["blue"], "blue": JUDGE["red"]})
    # A strong lamp cast changes every value but not the answer.
    cast = {
        name: (min(255, r), round(g * 0.8), round(b * 0.5)) for name, (r, g, b) in JUDGE.items()
    }
    assert _plausible(cast)


@pytest.mark.parametrize(
    ("edition", "width", "height"), [("a6", 105.0, 148.0), ("node", 85.6, 53.98)]
)
def test_the_square_is_exactly_where_the_guide_says(
    edition: str, width: float, height: float
) -> None:
    # Ten pixels per millimetre, card corner at (100, 200).
    corners = np.array([[0, 0], [width, 0], [width, height], [0, height]]) * 10 + (100, 200)
    square = bench.soil_square(corners.astype(np.float32), edition, (3000, 4000))
    assert square is not None
    middle = ((width + 75) * 10 + 100, height * 5 + 200)
    assert np.allclose(square.mean(axis=0), middle, atol=0.5)
    assert np.allclose(np.ptp(square, axis=0), (300, 300), atol=0.5)
