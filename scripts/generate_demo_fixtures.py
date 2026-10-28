"""Generate successful, replayable Sudoku runs for the static GitHub Pages demo."""

from __future__ import annotations

import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.solvers import brute_force_events, genetic_events, mrv_events  # noqa: E402
from main import generate_random_board_unique  # noqa: E402

OUTPUT = ROOT / "public" / "data"
COUNTS = {"facile": (1, 4), "moyen": (2, 5), "difficile": (3, 3)}
MAX_GENETIC_TRIALS_PER_PUZZLE = 3
MAX_PUZZLE_TRIALS = 20
MAX_STEPS_PER_SOLVER = 180
GENETIC_POPULATION = 40
GENETIC_MAX_GENERATIONS = 30000
BASE_SEED = 20271103


def flatten(grid: list[list[int]]) -> list[int]:
    return [value for row in grid for value in row]


def compact_steps(events: list[dict], cap: int = MAX_STEPS_PER_SOLVER) -> list[dict]:
    steps = [event for event in events if event.get("type") == "step"]
    if len(steps) <= cap:
        return steps
    indexes = sorted({round(index * (len(steps) - 1) / (cap - 1)) for index in range(cap)})
    return [steps[index] for index in indexes]


def find_genetic_run(grid: list[list[int]], seed_base: int) -> tuple[list[dict], dict, int] | None:
    for trial in range(1, MAX_GENETIC_TRIALS_PER_PUZZLE + 1):
        random.seed(seed_base + trial * 7919)
        events = list(genetic_events(
            grid, population_size=GENETIC_POPULATION,
            max_generations=GENETIC_MAX_GENERATIONS, frame_delay=0,
        ))
        result = events[-1]["result"]
        if result["solved"]:
            return events, result, trial
        print(f"    essai génétique {trial}: échec à {result['attempts'] // GENETIC_POPULATION} générations", flush=True)
    return None


def create_fixture(difficulty: str, level: int, number: int) -> dict:
    fixture_id = f"{difficulty}-{number:02d}"
    for puzzle_trial in range(1, MAX_PUZZLE_TRIALS + 1):
        random.seed(BASE_SEED + level * 100000 + number * 1000 + puzzle_trial)
        puzzle = generate_random_board_unique(difficulty=level)
        solved = find_genetic_run(puzzle, BASE_SEED + level * 100000 + number * 10000 + puzzle_trial * 100)
        if solved is None:
            print(f"  {fixture_id}: run génétique infructueuse, nouvelle grille", flush=True)
            continue

        genetic_events_list, genetic_result, genetic_trial = solved
        mrv_event_list = list(mrv_events(puzzle, frame_delay=0))
        mrv_result = mrv_event_list[-1]["result"]
        if not mrv_result["solved"]:
            raise RuntimeError(f"Le solveur MRV n'a pas résolu {fixture_id}.")
        random.seed(BASE_SEED + level * 100000 + number * 1000 + puzzle_trial)
        brute_events_list = list(brute_force_events(puzzle, sample_every=80, frame_delay=0))
        brute_result = brute_events_list[-1]["result"]
        if not brute_result["solved"]:
            raise RuntimeError(f"Le brute force n'a pas résolu {fixture_id}.")

        flat = flatten(puzzle)
        return {
            "puzzle": {
                "id": fixture_id,
                "difficulty": difficulty,
                "givens": sum(value != 0 for value in flat),
                "cells": flat,
            },
            "runs": {
                "bruteforce": {
                    "steps": compact_steps(brute_events_list),
                    "result": brute_result,
                },
                "genetic": {
                    "steps": compact_steps(genetic_events_list),
                    "result": genetic_result,
                    "successfulTrial": genetic_trial,
                },
                "mrv": {
                    "steps": compact_steps(mrv_event_list),
                    "result": mrv_result,
                },
            },
        }
    raise RuntimeError(f"Impossible de trouver une run génétique réussie pour {fixture_id}.")


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    manifest = []
    for difficulty, (level, count) in COUNTS.items():
        for number in range(1, count + 1):
            fixture_id = f"{difficulty}-{number:02d}"
            target = OUTPUT / f"{fixture_id}.json"
            if target.exists():
                saved = json.loads(target.read_text(encoding="utf-8"))
                if saved.get("runs", {}).get("genetic", {}).get("result", {}).get("solved"):
                    if "mrv" not in saved.get("runs", {}):
                        cells = saved["puzzle"]["cells"]
                        grid = [cells[row * 9:(row + 1) * 9] for row in range(9)]
                        events = list(mrv_events(grid, frame_delay=0))
                        result = events[-1]["result"]
                        if not result["solved"]:
                            raise RuntimeError(f"Le solveur MRV n'a pas résolu {fixture_id}.")
                        saved.setdefault("runs", {})["mrv"] = {
                            "steps": compact_steps(events), "result": result,
                        }
                        target.write_text(
                            json.dumps(saved, ensure_ascii=False, separators=(",", ":")) + "\n",
                            encoding="utf-8",
                        )
                        print(f"{fixture_id}: exécution MRV ajoutée", flush=True)
                    else:
                        print(f"{fixture_id}: JSON déjà généré, conservé", flush=True)
                    manifest.append(saved["puzzle"])
                    continue
            print(f"Création de {fixture_id}…", flush=True)
            fixture = create_fixture(difficulty, level, number)
            target.write_text(json.dumps(fixture, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
            manifest.append(fixture["puzzle"])
            genetic = fixture["runs"]["genetic"]["result"]
            print(
                f"  OK: {len(fixture['runs']['bruteforce']['steps'])} étapes brute force, "
                f"{len(fixture['runs']['genetic']['steps'])} étapes génétiques, "
                f"{len(fixture['runs']['mrv']['steps'])} étapes MRV, "
                f"génétique résolu en {genetic['attempts'] // GENETIC_POPULATION} générations "
                f"(essai {fixture['runs']['genetic']['successfulTrial']})",
                flush=True,
            )
    (OUTPUT / "index.json").write_text(
        json.dumps({"fixtures": manifest}, ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )
    print(f"Écrit {len(manifest)} grilles dans {OUTPUT}", flush=True)


if __name__ == "__main__":
    main()
