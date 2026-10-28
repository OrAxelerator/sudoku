"""Relie les algorithmes Python du projet au flux d'événements utilisé par le front."""

from __future__ import annotations

import time
from collections.abc import Iterator
from queue import Full, Queue
from threading import Event, Thread

Grid = list[list[int]]


def _valid_puzzle(grid: object) -> bool:
    if not isinstance(grid, list) or len(grid) != 9:
        return False
    if any(not isinstance(row, list) or len(row) != 9 for row in grid):
        return False
    if any(type(value) is not int or not 0 <= value <= 9 for row in grid for value in row):
        return False

    from main import is_valid

    copied = [row[:] for row in grid]
    for row in range(9):
        for col in range(9):
            value = copied[row][col]
            if value:
                copied[row][col] = 0
                valid = is_valid(copied, row, col, value)
                copied[row][col] = value
                if not valid:
                    return False
    return True


def solver_events(
    source: object, solver: str, *, frame_delay: float = 0.015
) -> Iterator[dict]:
    """Appelle un solveur racine et traduit ses callbacks dans le format du front."""
    if solver not in {"bruteforce", "genetic", "mrv"}:
        raise ValueError("Solveur inconnu.")
    if not _valid_puzzle(source):
        raise ValueError("La grille doit être un Sudoku 9×9 valide (0 = case vide).")

    puzzle: Grid = [row[:] for row in source]  # type: ignore[union-attr]
    empty_count = sum(value == 0 for row in puzzle for value in row)
    empty_indexes = [i for i in range(81) if puzzle[i // 9][i % 9] == 0]
    events: Queue[dict | None] = Queue(maxsize=1)
    cancelled = Event()
    active_elapsed = 0.0
    active_segment = time.perf_counter()

    def put_event(event: dict | None) -> None:
        while not cancelled.is_set():
            try:
                events.put(event, timeout=0.1)
                return
            except Full:
                continue

    def send_step(
        grid: Grid,
        changed: list[int],
        focus: int | None,
        attempts: int,
        progress: float,
        meta: dict[str, int],
    ) -> None:
        nonlocal active_elapsed, active_segment
        if cancelled.is_set():
            raise InterruptedError("Flux interrompu.")
        active_elapsed += time.perf_counter() - active_segment
        put_event({
            "type": "step",
            "grid": [value for row in grid for value in row],
            "changed": changed,
            "focus": focus,
            "attempts": attempts,
            "elapsedMs": active_elapsed * 1000,
            "progress": max(0.0, min(1.0, progress)),
            "meta": meta,
        })
        if frame_delay:
            time.sleep(frame_delay)
        active_segment = time.perf_counter()

    def run() -> None:
        nonlocal active_elapsed
        try:
            if solver == "bruteforce":
                from main import solve

                stats: dict[str, int] = {}

                def brute_step(grid, index, attempts, depth, backtracks, _max_depth, _empty):
                    send_step(
                        grid, [index], index, attempts, depth / max(1, empty_count),
                        {"depth": depth, "backtracks": backtracks},
                    )

                solved_grid = solve(
                    puzzle, on_step=brute_step, sample_every=5, verbose=False, stats_out=stats,
                )
                result_grid = solved_grid or puzzle
                solved = solved_grid is not None
                attempts = stats.get("attempts", 0)
                result_details = [
                    {"label": "retours arrière", "value": f"{stats.get('backtracks', 0):,}".replace(",", " ")},
                    {"label": "profondeur max", "value": f"{stats.get('max_depth', 0)} / {empty_count}"},
                    {"label": "stratégie", "value": "DFS, ordre ligne par ligne"},
                ]
                complexity = "O(9ᵐ)"
                complexity_note = f"m = {empty_count} cases vides"

            elif solver == "mrv":
                from mdr_algo import SudokuMRV

                stats = {}
                sudoku = SudokuMRV([row[:] for row in puzzle])

                def mrv_step(grid, index, attempts, depth, backtracks, _max_depth, _empty):
                    send_step(
                        grid, [index], index, attempts, depth / max(1, empty_count),
                        {"depth": depth, "backtracks": backtracks},
                    )

                solved = sudoku.resoudre(on_step=mrv_step, stats_out=stats)
                result_grid = sudoku.grille
                attempts = stats.get("attempts", 0)
                result_details = [
                    {"label": "retours arrière", "value": f"{stats.get('backtracks', 0):,}".replace(",", " ")},
                    {"label": "profondeur max", "value": f"{stats.get('max_depth', 0)} / {empty_count}"},
                    {"label": "stratégie", "value": "MRV, case avec le moins de possibilités"},
                ]
                complexity = "O(9ᵐ)"
                complexity_note = f"m = {empty_count} cases vides · choix MRV"

            else:
                from test_genetic_sudoku import Evolution

                population_size = 75
                simulation = Evolution(puzzle, pop_taille=population_size, taux_mutation=0.01)
                best_grid = [row[:] for row in puzzle]
                best_errors = empty_count

                def genetic_step(individual, generation, genetic_solved):
                    nonlocal best_grid, best_errors
                    best_grid = individual.remplir([row[:] for row in puzzle])
                    best_errors = round((1 / individual.fitness) - 1) if individual.fitness else empty_count
                    if generation % 20 != 0 and not genetic_solved and generation < 30000:
                        return
                    send_step(
                        best_grid, empty_indexes,
                        None, generation * population_size, individual.fitness,
                        {"generation": generation, "conflicts": best_errors},
                    )

                solved, generations, best = simulation.resoudre(
                    max_generations=30000, on_generation=genetic_step,
                )
                result_grid = best.remplir([row[:] for row in puzzle])
                attempts = generations * population_size
                best_errors = round((1 / best.fitness) - 1) if best.fitness else empty_count
                result_details = [
                    {"label": "générations", "value": f"{generations} / 30000"},
                    {"label": "population", "value": str(population_size)},
                    {"label": "conflits restants", "value": str(best_errors)},
                ]
                complexity = "O(G·P·n)"
                complexity_note = f"G = {generations}, P = {population_size}, n = {empty_count}"

            active_elapsed += time.perf_counter() - active_segment
            put_event({
                "type": "done",
                "result": {
                    "solver": solver,
                    "solved": solved,
                    "grid": [value for row in result_grid for value in row],
                    "timeMs": active_elapsed * 1000,
                    "attempts": attempts,
                    "complexity": complexity,
                    "complexityNote": complexity_note,
                    "details": result_details,
                },
            })
        except InterruptedError:
            pass
        finally:
            put_event(None)

    worker = Thread(target=run, daemon=True)
    worker.start()
    try:
        while True:
            event = events.get()
            if event is None:
                break
            yield event
    finally:
        cancelled.set()


def brute_force_events(source: object, *, frame_delay: float = 0.015) -> Iterator[dict]:
    return solver_events(source, "bruteforce", frame_delay=frame_delay)


def genetic_events(source: object, *, frame_delay: float = 0.012) -> Iterator[dict]:
    return solver_events(source, "genetic", frame_delay=frame_delay)


def mrv_events(source: object, *, frame_delay: float = 0.015) -> Iterator[dict]:
    return solver_events(source, "mrv", frame_delay=frame_delay)
