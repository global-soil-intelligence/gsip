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
from pipeline.compare_soils import CAVEAT, COMPARISON_VERSION, MIN_LIGHTNESS_GAP, compare, message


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


def clipped(share: float, level: int) -> np.ndarray:
    region = patch((120, 90, 70), 1000)
    region[: round(1000 * share), 0] = level
    return region


@pytest.mark.parametrize(
    ("region", "reason"),
    [
        (patch(80, 399), "too_small"),
        (patch(80, 400), ""),
        # One blown channel is enough to spoil a pixel's colour.
        (clipped(0.051, 250), "too_bright"),
        (clipped(0.05, 250), ""),
        (clipped(1.0, 249), ""),
        (patch((11, 5, 5)), "too_dark"),
        (patch((12, 5, 5)), ""),
    ],
)
def test_each_refusal_starts_exactly_at_its_limit(region: np.ndarray, reason: str) -> None:
    for pair in ((region, DARK), (DARK, region)):
        result = compare(*pair, both_dry=True)
        assert result.reason == reason
        assert (result.verdict == "retake") == bool(reason)


def test_a_gap_exactly_at_the_cut_off_is_an_answer(monkeypatch: pytest.MonkeyPatch) -> None:
    gap = compare(DARK, PALE, both_dry=True).lightness_gap
    assert gap is not None
    monkeypatch.setattr("pipeline.compare_soils.MIN_LIGHTNESS_GAP", -gap)
    assert compare(DARK, PALE, both_dry=True).verdict == "first"
    monkeypatch.setattr("pipeline.compare_soils.MIN_LIGHTNESS_GAP", np.nextafter(-gap, 100))
    assert compare(DARK, PALE, both_dry=True).verdict == "too_close"


def test_dry_must_be_a_plain_yes_or_no() -> None:
    for vague in (None, 1, "yes", np.True_):
        with pytest.raises(TypeError, match="both_dry"):
            compare(DARK, PALE, both_dry=vague)  # type: ignore[arg-type]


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
    assert "one photo" in CAVEAT and "same light" in CAVEAT
    refused = message(compare(DARK, PALE, both_dry=False))
    assert "dry" in refused and "richer" not in refused


def scene(soil: tuple[int, int, int], at: tuple[int, int] = (384, 500)) -> np.ndarray:
    """A dish with a dark crust at its edge, on paper with four printed corner squares."""

    image = np.full((1024, 768, 3), 205, np.uint8)
    cv2.circle(image, at, 160, (20, 20, 20), -1)
    cv2.circle(image, at, 125, soil, -1)
    for across in (-1, 1):
        for down in (-1, 1):
            x, y = at[0] + across * 150, at[1] + down * 150
            cv2.rectangle(image, (x - 28, y - 28), (x + 28, y + 28), (0, 0, 0), -1)
    # Paper just past the ring is marked, so reaching too far shows.
    cv2.circle(image, at, 236, (150, 0, 0), 8)
    return image


def test_only_clean_soil_and_clean_paper_are_cut_out() -> None:
    photo = bench.cut(scene((90, 70, 50), at=(370, 560)))
    assert photo is not None and len(photo.soil) >= 4000
    assert (photo.soil == [90, 70, 50]).all()
    assert len(photo.paper) and (photo.paper == 205).all()
    assert bench.cut(np.full((1024, 768, 3), 205, np.uint8)) is None


def test_matching_exposure_removes_a_difference_in_light_only() -> None:
    bright = bench.Photo(patch((120, 95, 70)), patch(205))
    dim = bench.Photo(
        *(bench._encoded(bench._linear(part) * 0.4) for part in (bright.soil, bright.paper))
    )
    assert compare(bright.soil, dim.soil, both_dry=True).verdict == "second"
    one, two = bench.match_exposure(bright, dim)
    assert np.abs(one.astype(int) - two.astype(int)).max() <= 1
    # Halfway between the two, not either photo's own exposure.
    assert dim.soil[0, 0] < one[0, 0] < bright.soil[0, 0]


def photos(levels: list[int], paper: int | list[int] = 205) -> list[bench.Photo]:
    papers = [paper] * len(levels) if isinstance(paper, int) else paper
    return [
        bench.Photo(patch(level), patch(sheet)) for level, sheet in zip(levels, papers, strict=True)
    ]


def tally(entry: dict[str, int]) -> tuple[int, int, int]:
    return entry["pairs"], entry["answered"], entry["right"]


def test_every_score_comes_from_its_own_photos() -> None:
    # Phone a: exposure steady. Soils 0-2 follow the rule; soil 3 is dark but poor.
    # Phone b: soils 1 and 3 were shot dim, and soil 0 so dark that it is refused as taken.
    carbon, places = np.array([30.0, 20.0, 10.0, 5.0]), ["x", "x", "y", "y"]
    a = photos([60, 100, 150, 62])
    b = photos([10, 50, 150, 160], [40, 100, 205, 205])
    report = json.loads(json.dumps(bench.evaluate({"a": a, "b": b}, carbon, places)))
    first, second = report["one_phone"]

    # a: right 0-1, 0-2, 1-2; wrong 1-3, 2-3; too close 0-3.
    assert tally(first["matched_exposure"]) == tally(first["as_taken"]) == (6, 5, 3)
    assert first["matched_exposure"]["right_share"] == pytest.approx(3 / 5)
    assert first["matched_exposure"]["answered_share"] == pytest.approx(5 / 6)
    assert (tally(first["same_place"]), tally(first["different_place"])) == ((2, 2, 1), (4, 3, 2))
    # Ratios 1.5, 3, 6, 2, 4, 2: a band starts at its lower edge.
    assert [tally(band) for band in first["by_carbon_ratio"]] == [
        (0, 0, 0),
        (1, 1, 1),
        (2, 2, 1),
        (3, 2, 1),
    ]
    # With no cut-off, soil 0 beats soil 3 by a hair, and rightly.
    assert [tally(row) for row in first["by_cut_off"]][0] == (6, 6, 4)
    assert [row["cut_off"] for row in first["by_cut_off"]] == list(bench.CUT_OFFS)
    assert tally(first["by_cut_off"][3]) == tally(first["matched_exposure"])
    assert (first["refused_matched"], first["refused_as_taken"]) == (0, 0)

    # b as taken: three refusals; 1-2 and 1-3 right; 2-3 too close.
    assert second["refused_as_taken"] == 3 and tally(second["as_taken"]) == (6, 2, 2)
    # b matched: worked out below from the engine itself, pair by pair.
    pairs = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
    verdicts = [compare(*bench.match_exposure(b[i], b[j]), both_dry=True).verdict for i, j in pairs]
    expected = (6, 6 - verdicts.count("too_close") - verdicts.count("retake"))
    assert tally(second["matched_exposure"]) == (*expected, verdicts.count("first"))
    assert second["refused_matched"] == verdicts.count("retake")
    assert tally(second["matched_exposure"]) != tally(second["as_taken"])

    across = report["two_phones"][0]
    assert across["phones"] == ["a", "b"]
    for label, match in (("matched_exposure", True), ("as_taken", False)):
        cross = [
            compare(
                *(bench.match_exposure(a[i], b[j]) if match else (a[i].soil, b[j].soil)),
                both_dry=True,
            ).verdict
            for i, j in [*pairs, *((n, n) for n in range(4))]
        ]
        calls = [verdict for verdict in cross[:6] if verdict in ("first", "second")]
        assert tally(across[label]) == (6, len(calls), calls.count("first"))
        same = sum(verdict in ("first", "second") for verdict in cross[6:])
        assert across[f"same_soil_ranked_{label}"] == same
    assert across["same_soil_ranked_as_taken"] != across["same_soil_ranked_matched_exposure"]


def test_equal_carbon_is_not_scored() -> None:
    report = bench.evaluate(
        {"a": photos([50, 100, 150])}, np.array([9.0, 4.0, 4.0]), ["x", "y", "z"]
    )
    main = report["one_phone"][0]["matched_exposure"]  # type: ignore[index]
    assert (main["pairs"], main["right_share"], main["interval_95"]) == (2, 1.0, [1.0, 1.0])


def test_identical_soils_are_never_answered_even_with_no_cut_off() -> None:
    report = bench.evaluate({"a": photos([90, 90])}, np.array([9.0, 4.0]), ["x", "y"])
    phone = report["one_phone"][0]  # type: ignore[index]
    assert [row["answered"] for row in phone["by_cut_off"]] == [0] * len(bench.CUT_OFFS)


def test_a_soil_still_unusable_after_matching_is_counted_as_refused() -> None:
    report = bench.evaluate({"a": photos([3, 150])}, np.array([9.0, 4.0]), ["x", "y"])
    phone = report["one_phone"][0]  # type: ignore[index]
    assert (phone["refused_matched"], phone["refused_as_taken"]) == (1, 1)


def test_the_interval_redraws_soils_not_pairs() -> None:
    # Every draw of four soils, worked through in full, against the sampled interval.
    pairs = np.array([(i, j) for i in range(4) for j in range(i + 1, 4)])
    right = np.array([True, True, False, True, False, False])
    shares = []
    for draw in np.ndindex(4, 4, 4, 4):
        times = np.bincount(draw, minlength=4)
        weight = times[pairs[:, 0]] * times[pairs[:, 1]]
        if weight.sum():
            shares.append((right * weight).sum() / weight.sum())
    result = bench.score(np.ones(6, bool), right, pairs, 4)
    assert result["interval_95"] == pytest.approx(np.quantile(shares, (0.025, 0.975)), abs=0.02)
    # One soil linked to eleven others: weighting only one end of a pair would be too narrow.
    links = np.array([(0, n) for n in range(1, 12)])
    star = bench.score(np.ones(11, bool), np.arange(11) < 6, links, 12)
    assert isinstance(star["interval_95"], list)
    assert star["interval_95"][1] - star["interval_95"][0] > 0.5
    silent = bench.score(np.zeros(6, bool), right, pairs, 4)
    assert (silent["answered"], silent["right_share"], silent["interval_95"]) == (0, None, None)


def test_a_darkened_copy_of_a_soil_is_counted_when_it_fools_the_engine() -> None:
    soils = photos([60, 200])
    # A pale soil loses more lightness for the same share of light.
    assert [bench.darkened(soils, kept) for kept in (1.0, 0.7, 0.4)] == [0, 1, 2]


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


def test_duplicate_unmatched_or_empty_values_stop_the_run(tmp_path: Path) -> None:
    files = dataset(tmp_path)
    index, reference = files["index"].read_text(), files["reference"].read_text()

    def loads(index_text: str, reference_text: str, problem: str) -> None:
        files["index"].write_text(index_text)
        files["reference"].write_text(reference_text)
        with pytest.raises(ValueError, match=problem):
            bench.load(files["images"], files["index"], files["reference"])

    loads(index + index.splitlines()[1] + "\n", reference, "listed twice")
    loads(index, reference + "ZZ_AA_001,4\n", "listed twice")
    loads(index, "\n".join(reference.splitlines()[:-1]) + "\n", "no laboratory value")
    loads(index, reference.replace("21.0", "0"), "not positive")


def test_the_phone_and_this_code_share_one_set_of_answers() -> None:
    """apps/site-web/tests/compareSoils.test.ts reads the same file (SPEC section 19, S3)."""

    path = Path(__file__).parent / "fixtures" / "compare-soils.json"
    shared = json.loads(path.read_text())
    assert shared["comparison_version"] == COMPARISON_VERSION
    seen = set()
    for case in shared["cases"]:
        regions = [
            np.concatenate([np.full((count, 3), colour, np.uint8) for *colour, count in runs])
            for runs in (case["first"], case["second"])
        ]
        result = compare(*regions, both_dry=case["both_dry"])
        assert (result.verdict, result.reason) == (case["verdict"], case["reason"]), case["name"]
        if case["lightness_gap"] is None:
            assert result.lightness_gap is None
        else:
            assert result.lightness_gap == pytest.approx(case["lightness_gap"], abs=1e-6)
        seen.add((result.verdict, result.reason))
    assert len(seen) == 7
