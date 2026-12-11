import json
from datetime import date

from smart_fridge_chef.dictionary import load_ingredients
from smart_fridge_chef.eval_report import build_report, collect_scans, model_from_run_name, total


def item(ingredient_id, visibility="visible"):
    return {"ingredient_id": ingredient_id, "label": "x", "quantity": 1, "unit": "pcs", "visibility": visibility}


def prediction(*ids):
    return {"items": [{"ingredient_id": i, "label": "x", "quantity": 1, "unit": "pcs", "confidence": "high"} for i in ids]}


def write_scan(root, scan_id, truth_items, runs):
    folder = root / scan_id
    folder.mkdir()
    truth = {"scan_id": scan_id, "date": "2026-12-01", "photos": {"door.jpg": "door"}, "items": truth_items}
    (folder / "ground_truth.json").write_text(json.dumps(truth), encoding="utf-8")
    for run_name, predicted, info in runs:
        (folder / f"pred_{run_name}.json").write_text(json.dumps(prediction(*predicted)), encoding="utf-8")
        if info is not None:
            (folder / f"metrics_{run_name}.json").write_text(json.dumps(info), encoding="utf-8")


def test_model_from_run_name():
    assert model_from_run_name("gemini-3.6-flash_1500px_20261112-101500") == "gemini-3.6-flash"
    assert model_from_run_name("gemini-3.1-flash-lite_1500px_app_20261120-120000") == "gemini-3.1-flash-lite"
    assert model_from_run_name("gemini-3.1-flash-lite") == "gemini-3.1-flash-lite"


def test_collect_scans_recomputes_metrics_and_reads_run_info(tmp_path):
    write_scan(
        tmp_path,
        "scan_001",
        [item("egg"), item("milk", "partial"), item(None)],
        [("m_1500px_20261201-100000", ["egg", "onion"], {"model": "gemini-x", "source": "app", "seconds": 4.2})],
    )
    (tmp_path / "no_truth").mkdir()

    [scan] = collect_scans(tmp_path)
    [run] = scan.runs
    assert (run.model, run.source, run.seconds) == ("gemini-x", "app", 4.2)
    assert run.metrics.found == 1
    assert run.metrics.hallucinations == ["onion"]
    assert run.metrics.expected_by_visibility == {"visible": 1, "partial": 1, "hidden": 0}
    assert run.metrics.found_by_visibility == {"visible": 1, "partial": 0, "hidden": 0}


def test_run_without_metrics_file_takes_model_from_file_name(tmp_path):
    write_scan(tmp_path, "scan_001", [item("egg")], [("gemini-lite", ["egg"], None)])
    [scan] = collect_scans(tmp_path)
    assert scan.runs[0].model == "gemini-lite"
    assert scan.runs[0].source == "cli"
    assert scan.runs[0].seconds is None


def test_totals_pool_counts_instead_of_averaging_percentages(tmp_path):
    # Mały skan: 1 z 1 (100%). Duży: 1 z 4 (25%). Średnia procentów dałaby 62,5%, suma daje 2 z 5 = 40%.
    write_scan(tmp_path, "scan_001", [item("egg")], [("m", ["egg"], {"seconds": 2})])
    write_scan(
        tmp_path,
        "scan_002",
        [item("egg"), item("milk"), item("butter", "partial"), item("lemon", "hidden")],
        [("m", ["egg", "egg"], {"seconds": 6})],
    )
    totals = total([run for scan in collect_scans(tmp_path) for run in scan.runs])

    assert totals.recall == 2 / 5
    assert totals.precision == 2 / 3
    assert totals.recall_of("visible") == 2 / 3
    assert totals.recall_of("partial") == 0
    assert totals.recall_of("hidden") == 0
    assert totals.duplicates == {"egg": 1}
    assert totals.missed == {"milk": 1, "butter": 1, "lemon": 1}
    assert totals.median_seconds == 4
    assert (totals.scans, totals.runs) == (2, 2)


def test_water_is_left_out_of_the_dataset_description(tmp_path):
    write_scan(tmp_path, "scan_001", [item("egg"), item("water")], [("m", ["egg"], None)])
    report = build_report(collect_scans(tmp_path), load_ingredients(), date(2026, 12, 10))
    assert "Produktów ze słownika na ręcznych listach: 1 " in report


def test_report_has_every_model_and_polish_names(tmp_path):
    write_scan(
        tmp_path,
        "scan_001",
        [item("egg"), item("butter", "partial")],
        [("model-a", ["egg"], None), ("model-b", ["egg", "onion"], None)],
    )
    report = build_report(collect_scans(tmp_path), load_ingredients(), date(2026, 12, 10))

    assert "Wygenerowane 10.12.2026" in report
    assert "| `model-a` | 1 | 1 | 50% (1/2) |" in report
    assert "| `model-b` | 1 | 1 | 50% (1/2) |" in report
    assert "Pominięte: masło (2)" not in report  # każdy model ma swoją listę
    assert report.count("Pominięte: masło") == 2
    assert "Halucynacje: cebula" in report


def test_report_lists_scan_notes_and_ignored_ids(tmp_path):
    write_scan(tmp_path, "scan_001", [item("egg")], [("m", ["egg", "honey"], None)])
    path = tmp_path / "scan_001" / "ground_truth.json"
    truth = json.loads(path.read_text(encoding="utf-8"))
    truth["notes"] = "Lista spisana ze zdjęć."
    truth["ignored_ids"] = {"honey": "nie wiemy, co jest w słoiku"}
    path.write_text(json.dumps(truth), encoding="utf-8")

    report = build_report(collect_scans(tmp_path), load_ingredients(), date(2026, 12, 10))
    assert "- **scan_001**: Lista spisana ze zdjęć." in report
    assert "Nie liczymy `honey` (miód): nie wiemy, co jest w słoiku" in report
    assert "| `m` | 1 | 1 | 100% (1/1) |" in report


def test_report_has_no_notes_section_without_notes(tmp_path):
    write_scan(tmp_path, "scan_001", [item("egg")], [("m", ["egg"], None)])
    report = build_report(collect_scans(tmp_path), load_ingredients(), date(2026, 12, 10))
    assert "Uwagi do skanów" not in report
