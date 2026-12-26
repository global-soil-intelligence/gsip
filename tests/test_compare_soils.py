"""The two-soil comparison and its benchmark, on invented photos only (WP-LIB-6B)."""

import csv
import hashlib
import json
import sys
from pathlib import Path

import cv2
import numpy as np
import pytest

from ml import phone_pair_benchmark as bench
from pipeline.compare_soils import CAVEAT, MIN_LIGHTNESS_GAP, compare, message


def patch(level: int | tuple[int, int, int], count: int = 900) -> np.ndarray:
    return np.full((count, 3), level, np.uint8)


DARK, PALE = patch((70, 55, 45)), patch((170, 135, 100))


def test_the_darker_dry_soil_is_called_richer_whichever_side_it_is_on() -> None:
    left, right = compare(DARK, PALE, both_dry=True), compare(PALE, DARK, both_dry=True)
    assert (left.verdict, right.verdict) == ("first", "second")
    assert left.lightness_gap is not None and right.lightness_gap is not None
    assert left.lightness_gap == pytest.approx(-right.lightness_gap)


def test_the_gap_decides_between_an_answer_and_too_close() -> None:
    seen = set()
    for level in range(100, 141):
        result = compare(patch(100), patch(level), both_dry=True)
        assert result.lightness_gap is not None
        assert (result.verdict == "first") == (-result.lightness_gap >= MIN_LIGHTNESS_GAP)
        seen.add(result.verdict)
    assert seen == {"first", "too_close"}
    # Pinned: moving the cut-off after seeing the photos would void the benchmark.
    assert MIN_LIGHTNESS_GAP == 10.0


def test_no_answer_unless_the_person_says_both_are_dry() -> None:
    result = compare(DARK, PALE, both_dry=False)
    assert (result.verdict, result.reason, result.lightness_gap) == ("retake", "not_dry", None)
    with pytest.raises(TypeError):
        compare(DARK, PALE)  # type: ignore[call-arg]


@pytest.mark.parametrize(
    ("bad", "reason"),
    [(patch(80, 399), "too_small"), (patch(251), "too_bright"), (patch(5), "too_dark")],
)
def test_an_unusable_region_on_either_side_is_refused(bad: np.ndarray, reason: str) -> None:
    for pair in ((bad, DARK), (DARK, bad)):
        result = compare(*pair, both_dry=True)
        assert (result.verdict, result.reason) == ("retake", reason)


def test_stones_and_glints_do_not_move_the_answer() -> None:
    speckled = DARK.copy()
    speckled[:40] = 255
    assert compare(speckled, PALE, both_dry=True) == compare(DARK, PALE, both_dry=True)


def test_only_8_bit_rgb_is_accepted() -> None:
    for wrong in (DARK.astype(np.float64), DARK[:, :2]):
        with pytest.raises(ValueError, match="8-bit RGB"):
            compare(wrong, PALE, both_dry=True)


def test_messages_never_promise_an_amount_or_a_laboratory_result() -> None:
    answers = [
        compare(DARK, PALE, both_dry=True),
        compare(PALE, DARK, both_dry=True),
        compare(DARK, DARK, both_dry=True),
    ]
    for result in answers:
        assert message(result).endswith(CAVEAT)
        assert not any(character.isdigit() for character in message(result))
    refused = message(compare(DARK, PALE, both_dry=False))
    assert "dry" in refused and "richer" not in refused


def scene(
    soil: tuple[int, int, int], light: float = 1.0, at: tuple[int, int] = (400, 500)
) -> np.ndarray:
    image = np.full((1024, 768, 3), 205, np.uint8)
    cv2.circle(image, at, 160, soil, -1)
    return np.asarray(np.clip(image * light, 0, 255), np.uint8)


def test_the_soil_and_the_paper_are_cut_from_the_right_places() -> None:
    photo = bench.cut(scene((90, 70, 50), at=(350, 560)))
    assert photo is not None
    assert np.median(photo.soil, axis=0).tolist() == [90, 70, 50]
    assert (photo.soil == [90, 70, 50]).all() and (photo.paper == 205).all()
    assert bench.cut(np.full((1024, 768, 3), 205, np.uint8)) is None


def test_matching_exposure_removes_a_difference_in_light_only() -> None:
    bright, dim = bench.cut(scene((120, 95, 70))), bench.cut(scene((120, 95, 70), 0.6))
    assert bright is not None and dim is not None
    assert compare(bright.soil, dim.soil, both_dry=True).verdict == "second"
    assert compare(*bench.match_exposure(bright, dim), both_dry=True).verdict == "too_close"


def photos(levels: list[int]) -> list[bench.Photo]:
    return [bench.Photo(patch(level), patch(205)) for level in levels]


def test_scores_count_right_wrong_and_unanswered() -> None:
    # Soils 0-2 follow the rule; soil 3 is dark and poor, so all its answered pairs are wrong.
    levels, carbon = [60, 100, 150, 62], np.array([30.0, 20.0, 10.0, 5.0])
    report = bench.evaluate({"a": photos(levels)}, carbon, ["x", "x", "y", "y"])
    phone = report["one_phone"][0]  # type: ignore[index]
    main = phone["matched_exposure"]
    # Six pairs: three right, two wrong (3 against 1 and 2), one too close (0 and 3).
    assert (main["pairs"], main["answered"]) == (6, 5)
    assert main["right_share"] == pytest.approx(3 / 5)
    assert main["answered_share"] == pytest.approx(5 / 6, abs=1e-3)
    assert phone["same_place"]["pairs"] == 2 and phone["different_place"]["pairs"] == 4
    assert sum(band["pairs"] for band in phone["by_carbon_ratio"]) == 6


def test_equal_carbon_is_not_scored_and_perfect_order_scores_one() -> None:
    report = bench.evaluate(
        {"a": photos([50, 100, 150])}, np.array([9.0, 4.0, 4.0]), ["x", "y", "z"]
    )
    main = report["one_phone"][0]["matched_exposure"]  # type: ignore[index]
    assert (main["pairs"], main["right_share"], main["interval_95"]) == (2, 1.0, [1.0, 1.0])


def test_a_soil_ranked_against_itself_across_phones_is_reported() -> None:
    first, second = photos([60, 100, 150]), photos([60, 160, 150])
    report = bench.evaluate({"a": first, "b": second}, np.array([9.0, 4.0, 2.0]), ["x", "y", "z"])
    across = report["two_phones"][0]  # type: ignore[index]
    assert across["phones"] == ["a", "b"]
    assert across["same_soil_wrongly_ranked_as_taken"] == 1


def test_evaluate_refuses_missing_photos() -> None:
    with pytest.raises(ValueError, match="one photo of every soil"):
        bench.evaluate({"a": photos([60])}, np.array([9.0, 4.0]), ["x", "y"])


def dataset(root: Path) -> dict[str, Path]:
    soils = {"ZZ_AA_001": ((60, 45, 35), 21.0), "ZZ_AA_002": ((190, 150, 110), 3.0)}
    rows = []
    for device in ("1", "2"):
        (root / f"device{device}").mkdir()
        for name, (colour, _) in soils.items():
            path = root / f"device{device}" / f"{name}.png"
            cv2.imwrite(str(path), scene(colour)[:, :, ::-1])
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            rows.append([device, name, f"device{device}/{name}.png", digest])
    files = {"images": root, "index": root / "index.csv", "reference": root / "soc.csv"}
    with files["index"].open("w", newline="") as out:
        csv.writer(out).writerows([["device", "sample_id", "archive_path", "sha256"], *rows])
    with files["reference"].open("w", newline="") as out:
        values = [[name, value] for name, (_, value) in soils.items()]
        csv.writer(out).writerows([["sample_id", "SOC_g_kg"], *values])
    return files


def test_the_whole_run_writes_aggregates_only(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    files = dataset(tmp_path)
    output = tmp_path / "report.json"
    command = ["bench", *(str(part) for name in files for part in (f"--{name}", files[name]))]
    monkeypatch.setattr(sys, "argv", [*command, "--output", str(output)])
    bench.main()
    text = output.read_text()
    report = json.loads(text)
    assert report["min_lightness_gap"] == MIN_LIGHTNESS_GAP
    assert [phone["matched_exposure"]["right_share"] for phone in report["one_phone"]] == [1, 1]
    assert "ZZ_" not in text and '"AA"' not in text and "21.0" not in text
    with pytest.raises(SystemExit, match="already exists"):
        bench.main()


def test_a_changed_or_missing_photo_stops_the_run(tmp_path: Path) -> None:
    files = dataset(tmp_path)
    target = tmp_path / "device2" / "ZZ_AA_002.png"
    target.write_bytes(target.read_bytes() + b"x")
    with pytest.raises(ValueError, match="published hash"):
        bench.load(files["images"], files["index"], files["reference"])
    lines = files["index"].read_text().splitlines()
    files["index"].write_text("\n".join(lines[:-1]) + "\n")
    with pytest.raises(ValueError, match="has no photo"):
        bench.load(files["images"], files["index"], files["reference"])
