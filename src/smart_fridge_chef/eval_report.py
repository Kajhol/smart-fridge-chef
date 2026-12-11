"""Zbiorcze wyniki rozpoznawania (D-003): wszystkie skany i przebiegi modeli w jednej tabeli Markdown.

Metryki są przeliczane od nowa z aktualnych `ground_truth.json` i zapisanych `pred_*.json`,
więc poprawki w ręcznych listach od razu są w wynikach, bez nowych wywołań modelu.
"""

import argparse
import json
import statistics
import sys
from collections import Counter
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from smart_fridge_chef.cli import GROUND_TRUTH_FILE, PHOTO_SUFFIXES
from smart_fridge_chef.dictionary import Ingredient, load_ingredients
from smart_fridge_chef.evaluation import (
    IGNORED_IDS,
    VISIBILITY_ORDER,
    GroundTruth,
    ScanMetrics,
    TruthItem,
    Visibility,
    evaluate,
    f1_score,
    load_ground_truth,
    ratio,
)
from smart_fridge_chef.vision.schema import ScanResult

DEFAULT_SCANS_DIR = Path(__file__).parents[2] / "data" / "scans"
VISIBILITY_PL: dict[Visibility, str] = {"visible": "widoczne", "partial": "częściowo", "hidden": "schowane"}
TOP_ERRORS = 8


@dataclass
class Run:
    scan_id: str
    model: str
    source: str
    seconds: float | None
    metrics: ScanMetrics


@dataclass
class Scan:
    truth: GroundTruth
    photos: int
    runs: list[Run]


@dataclass
class Totals:
    runs: int
    scans: int
    expected: int
    predicted: int
    found: int
    expected_by_visibility: dict[Visibility, int]
    found_by_visibility: dict[Visibility, int]
    missed: Counter[str]
    hallucinations: Counter[str]
    duplicates: Counter[str]
    median_seconds: float | None

    @property
    def recall(self) -> float | None:
        return ratio(self.found, self.expected)

    @property
    def precision(self) -> float | None:
        return ratio(self.found, self.predicted)

    @property
    def f1(self) -> float | None:
        return f1_score(self.precision, self.recall)

    def recall_of(self, visibility: Visibility) -> float | None:
        return ratio(self.found_by_visibility[visibility], self.expected_by_visibility[visibility])


def model_from_run_name(run_name: str) -> str:
    """`gemini-3.6-flash_1500px_20261112-101500` -> `gemini-3.6-flash` (nazwy modeli nie mają `_`)."""
    return run_name.split("_")[0]


def load_run(folder: Path, pred_path: Path, truth: GroundTruth) -> Run:
    run_name = pred_path.stem.removeprefix("pred_")
    info_path = folder / f"metrics_{run_name}.json"
    info = json.loads(info_path.read_text(encoding="utf-8")) if info_path.exists() else {}
    prediction = ScanResult.model_validate_json(pred_path.read_text(encoding="utf-8"))
    return Run(
        scan_id=truth.scan_id,
        model=info.get("model") or model_from_run_name(run_name),
        source=info.get("source", "cli"),
        seconds=info.get("seconds"),
        metrics=evaluate(truth, prediction),
    )


def collect_scans(scans_dir: Path) -> list[Scan]:
    scans: list[Scan] = []
    for truth_path in sorted(scans_dir.glob(f"*/{GROUND_TRUTH_FILE}")):
        folder = truth_path.parent
        truth = load_ground_truth(truth_path)
        runs = [load_run(folder, pred_path, truth) for pred_path in sorted(folder.glob("pred_*.json"))]
        photos = sum(path.suffix.lower() in PHOTO_SUFFIXES for path in folder.iterdir())
        scans.append(Scan(truth=truth, photos=photos or len(truth.photos), runs=runs))
    return scans


def total(runs: list[Run]) -> Totals:
    def visibility_sum(field: str) -> dict[Visibility, int]:
        return {
            visibility: sum(getattr(run.metrics, field).get(visibility, 0) for run in runs)
            for visibility in VISIBILITY_ORDER
        }

    seconds = [run.seconds for run in runs if run.seconds is not None]
    return Totals(
        runs=len(runs),
        scans=len({run.scan_id for run in runs}),
        expected=sum(run.metrics.expected for run in runs),
        predicted=sum(run.metrics.predicted for run in runs),
        found=sum(run.metrics.found for run in runs),
        expected_by_visibility=visibility_sum("expected_by_visibility"),
        found_by_visibility=visibility_sum("found_by_visibility"),
        missed=Counter(item for run in runs for item in run.metrics.missed),
        hallucinations=Counter(item for run in runs for item in run.metrics.hallucinations),
        duplicates=Counter(item for run in runs for item in run.metrics.duplicates),
        median_seconds=statistics.median(seconds) if seconds else None,
    )


def percent(value: float | None) -> str:
    return "–" if value is None else f"{value:.0%}"


def decimal(value: float | None) -> str:
    return "–" if value is None else f"{value:.2f}".replace(".", ",")


def seconds_text(value: float | None) -> str:
    return "–" if value is None else f"{value:.1f} s".replace(".", ",")


def recall_cell(found: int, expected: int) -> str:
    return "–" if not expected else f"{percent(found / expected)} ({found}/{expected})"


def names(counter: Counter[str], ingredients: dict[str, Ingredient]) -> str:
    if not counter:
        return "–"
    return ", ".join(
        f"{ingredients[item].name_pl if item in ingredients else item}"
        + (f" ({count})" if count > 1 else "")
        for item, count in counter.most_common(TOP_ERRORS)
    )


def table(header: list[str], rows: list[list[str]]) -> list[str]:
    align = ["---"] + ["--:"] * (len(header) - 1)
    return [
        "| " + " | ".join(header) + " |",
        "| " + " | ".join(align) + " |",
        *("| " + " | ".join(row) + " |" for row in rows),
    ]


def counted(item: TruthItem) -> bool:
    """Czy pozycja wchodzi do metryk (ta sama reguła co w `evaluate`)."""
    return item.ingredient_id is not None and item.ingredient_id not in IGNORED_IDS


def dataset_section(scans: list[Scan]) -> list[str]:
    items = [item for scan in scans for item in scan.truth.items]
    by_visibility = Counter(item.visibility for item in items if counted(item))
    rows = [
        [
            scan.truth.scan_id,
            f"{scan.truth.date:%d.%m.%Y}",
            str(scan.photos),
            str(sum(counted(item) for item in scan.truth.items)),
            *(str(sum(counted(item) and item.visibility == v for item in scan.truth.items)) for v in VISIBILITY_ORDER),
            str(sum(item.ingredient_id is None for item in scan.truth.items)),
            str(len(scan.runs)),
        ]
        for scan in scans
    ]
    visibility_text = ", ".join(f"{by_visibility[v]} {VISIBILITY_PL[v]}" for v in VISIBILITY_ORDER)
    return [
        "## Zbiór testowy",
        "",
        f"Skanów: {len(scans)}, zdjęć: {sum(scan.photos for scan in scans)}. "
        f"Produktów ze słownika na ręcznych listach: {sum(by_visibility.values())} ({visibility_text}). "
        f"Spoza słownika: {sum(item.ingredient_id is None for item in items)}, tych metryki nie liczą.",
        "",
        *table(
            ["Skan", "Data", "Zdjęcia", "Ze słownika", *VISIBILITY_PL.values(), "Spoza słownika", "Przebiegi"],
            rows,
        ),
    ]


def notes_section(scans: list[Scan], ingredients: dict[str, Ingredient]) -> list[str]:
    """Jak powstały ręczne listy i czego nie liczymy. Bez tego liczby z różnych skanów wyglądają na porównywalne."""
    lines = ["## Uwagi do skanów", ""]
    for scan in scans:
        if not scan.truth.notes and not scan.truth.ignored_ids:
            continue
        lines.append(f"- **{scan.truth.scan_id}**: {scan.truth.notes}".rstrip())
        for ingredient_id, reason in scan.truth.ignored_ids.items():
            name = ingredients[ingredient_id].name_pl if ingredient_id in ingredients else ingredient_id
            lines.append(f"  - Nie liczymy `{ingredient_id}` ({name}): {reason}")
    return lines if len(lines) > 2 else []


def summary_section(by_model: dict[str, Totals]) -> list[str]:
    rows = [
        [
            f"`{model}`",
            str(totals.scans),
            str(totals.runs),
            recall_cell(totals.found, totals.expected),
            *(recall_cell(totals.found_by_visibility[v], totals.expected_by_visibility[v]) for v in VISIBILITY_ORDER),
            percent(totals.precision),
            decimal(totals.f1),
            str(sum(totals.hallucinations.values())),
            str(sum(totals.duplicates.values())),
            seconds_text(totals.median_seconds),
        ]
        for model, totals in by_model.items()
    ]
    return [
        "## Podsumowanie według modelu",
        "",
        "Liczby zsumowane po wszystkich przebiegach danego modelu (recall = wszystkie znalezione / wszystkie "
        "oczekiwane), a nie średnia z procentów, więc większy skan waży więcej. Czas to mediana jednego skanu.",
        "",
        *table(
            ["Model", "Skany", "Przebiegi", "Recall", *(f"Recall: {name}" for name in VISIBILITY_PL.values()),
             "Precision", "F1", "Halucynacje", "Duplikaty", "Czas"],
            rows,
        ),
    ]


def runs_section(scans: list[Scan]) -> list[str]:
    rows = [
        [
            run.scan_id,
            f"`{run.model}`" + (" (aplikacja)" if run.source == "app" else ""),
            recall_cell(run.metrics.found, run.metrics.expected),
            *(recall_cell(run.metrics.found_by_visibility.get(v, 0), run.metrics.expected_by_visibility.get(v, 0))
              for v in ("visible", "partial")),
            percent(run.metrics.precision),
            decimal(run.metrics.f1),
            str(len(run.metrics.hallucinations)),
            str(len(run.metrics.duplicates)),
            seconds_text(run.seconds),
        ]
        for scan in scans
        for run in scan.runs
    ]
    return [
        "## Wszystkie przebiegi",
        "",
        *table(
            ["Skan", "Model", "Recall", "Recall: widoczne", "Recall: częściowo", "Precision", "F1",
             "Halucynacje", "Duplikaty", "Czas"],
            rows,
        ),
    ]


def errors_section(by_model: dict[str, Totals], ingredients: dict[str, Ingredient]) -> list[str]:
    lines = ["## Najczęstsze błędy", "", "W nawiasie: w ilu przebiegach (gdy więcej niż w jednym)."]
    for model, totals in by_model.items():
        lines += [
            "",
            f"**`{model}`**",
            "",
            f"- Pominięte: {names(totals.missed, ingredients)}",
            f"- Halucynacje: {names(totals.hallucinations, ingredients)}",
            f"- Duplikaty: {names(totals.duplicates, ingredients)}",
        ]
    return lines


def build_report(scans: list[Scan], ingredients: dict[str, Ingredient], today: date) -> str:
    runs = [run for scan in scans for run in scan.runs]
    models = sorted({run.model for run in runs})
    by_model = {model: total([run for run in runs if run.model == model]) for model in models}
    lines = [
        "# Wyniki rozpoznawania: wszystkie skany",
        "",
        f"Wygenerowane {today:%d.%m.%Y} przez `uv run eval-scans`. Metryki (D-003) są przeliczone na aktualnych "
        "ręcznych listach (`ground_truth.json`) i zapisanych odpowiedziach modeli (`pred_*.json`), bez nowych "
        "wywołań modelu. Pliku nie poprawiamy ręcznie, tylko generujemy od nowa.",
        "",
        *dataset_section(scans),
        "",
        *(notes + [""] if (notes := notes_section(scans, ingredients)) else []),
        *summary_section(by_model),
        "",
        *runs_section(scans),
        "",
        *errors_section(by_model, ingredients),
    ]
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Zbiorcze wyniki rozpoznawania ze wszystkich skanów.")
    parser.add_argument("--scans", type=Path, default=DEFAULT_SCANS_DIR, help="folder ze skanami scan_NNN")
    parser.add_argument("--out", type=Path, help="zapisz raport Markdown do pliku, np. docs/wyniki-zbiorcze.md")
    args = parser.parse_args()

    scans = collect_scans(args.scans)
    if not scans:
        raise SystemExit(f"Brak skanów z {GROUND_TRUTH_FILE} w {args.scans}")
    report = build_report(scans, load_ingredients(), date.today())

    if args.out:
        args.out.write_text(report, encoding="utf-8")
        print(f"Zapisano {args.out}")
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        print(report)
