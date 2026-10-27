"""Solveurs exposés par l'API, indépendants de Flask."""

from __future__ import annotations

import time
import random
import math
from collections.abc import Iterator

Grid = list[list[int]]


def _find_empty(grid: Grid) -> tuple[int, int] | None:
    for row in range(9):
        for col in range(9):
            if grid[row][col] == 0:
                return row, col
    return None


def _is_valid(grid: Grid, row: int, col: int, value: int) -> bool:
    if value in grid[row]:
        return False
    if any(grid[r][col] == value for r in range(9)):
        return False
    row_start, col_start = row // 3 * 3, col // 3 * 3
    return all(
        grid[r][c] != value
        for r in range(row_start, row_start + 3)
        for c in range(col_start, col_start + 3)
    )


def _valid_puzzle(grid: object) -> bool:
    if not isinstance(grid, list) or len(grid) != 9:
        return False
    if any(not isinstance(row, list) or len(row) != 9 for row in grid):
        return False
    if any(type(value) is not int or not 0 <= value <= 9 for row in grid for value in row):
        return False
    for row in range(9):
        for col in range(9):
            value = grid[row][col]
            if value:
                grid[row][col] = 0
                valid = _is_valid(grid, row, col, value)
                grid[row][col] = value
                if not valid:
                    return False
    return True


def brute_force_events(
    source: object, *, sample_every: int = 100, frame_delay: float = 0.015
) -> Iterator[dict]:
    """Yield periodic grid snapshots, then final timing and backtracking stats."""
    if not _valid_puzzle(source):
        raise ValueError("La grille doit être un Sudoku 9×9 valide (0 = case vide).")

    grid: Grid = [row[:] for row in source]  # type: ignore[union-attr]
    attempts = 0
    backtracks = 0
    depth = 0
    max_depth = 0
    solved = False
    last_emitted_attempt = 0
    active_elapsed = 0.0
    active_segment = time.perf_counter()

    def pause_clock() -> None:
        nonlocal active_elapsed
        active_elapsed += time.perf_counter() - active_segment

    def resume_clock() -> None:
        nonlocal active_segment
        active_segment = time.perf_counter()

    def snapshot(changed: list[int], focus: int | None) -> dict:
        return {
            "type": "step",
            "grid": [value for row in grid for value in row],
            "changed": changed,
            "focus": focus,
            "attempts": attempts,
            "elapsedMs": active_elapsed * 1000,
            "progress": min(1.0, depth / max(1, sum(value == 0 for row in source for value in row))),
            "meta": {"depth": depth, "backtracks": backtracks},
        }

    def search() -> Iterator[dict]:
        nonlocal attempts, backtracks, depth, max_depth, last_emitted_attempt
        empty = _find_empty(grid)
        if empty is None:
            return True
        row, col = empty
        index = row * 9 + col
        for value in range(1, 10):
            attempts += 1
            if not _is_valid(grid, row, col, value):
                continue
            grid[row][col] = value
            depth += 1
            max_depth = max(max_depth, depth)
            if attempts - last_emitted_attempt >= sample_every:
                last_emitted_attempt = attempts
                pause_clock()
                yield snapshot([index], index)
                if frame_delay:
                    time.sleep(frame_delay)
                resume_clock()
            result = yield from search()
            if result:
                return True
            grid[row][col] = 0
            depth -= 1
            backtracks += 1
            if attempts - last_emitted_attempt >= sample_every:
                last_emitted_attempt = attempts
                pause_clock()
                yield snapshot([index], index)
                if frame_delay:
                    time.sleep(frame_delay)
                resume_clock()
        return False

    solved = yield from search()
    pause_clock()
    elapsed_ms = active_elapsed * 1000
    yield {
        "type": "done",
        "result": {
            "solver": "bruteforce",
            "solved": solved,
            "grid": [value for row in grid for value in row],
            "timeMs": elapsed_ms,
            "attempts": attempts,
            "complexity": "O(9ᵐ)",
            "complexityNote": f"m = {sum(value == 0 for row in source for value in row)} cases vides",
            "details": [
                {"label": "retours arrière", "value": f"{backtracks:,}".replace(",", " ")},
                {"label": "profondeur max", "value": f"{max_depth} / {sum(value == 0 for row in source for value in row)}"},
                {"label": "stratégie", "value": "DFS, ordre ligne par ligne"},
            ],
        },
    }


def genetic_events(
    source: object, *, population_size: int = 40, max_generations: int = 30000,
    mutation_rate: float = 0.18, snapshot_every: int = 20, frame_delay: float = 0.012,
) -> Iterator[dict]:
    """Genetic Sudoku search preserving the 3×3 box digits in every chromosome."""
    if not _valid_puzzle(source):
        raise ValueError("La grille doit être un Sudoku 9×9 valide (0 = case vide).")
    puzzle: Grid = [row[:] for row in source]  # type: ignore[union-attr]
    empty = [r * 9 + c for r in range(9) for c in range(9) if puzzle[r][c] == 0]
    if not empty:
        yield {
            "type": "done", "result": {
                "solver": "genetic", "solved": True,
                "grid": [value for row in puzzle for value in row], "timeMs": 0,
                "attempts": 0, "complexity": "O(G·P·n)", "complexityNote": "grille déjà complète",
                "details": [{"label": "générations", "value": "0"}, {"label": "population", "value": str(population_size)}],
            },
        }
        return

    boxes: list[list[int]] = [[] for _ in range(9)]
    allowed: list[list[int]] = [[] for _ in range(9)]
    for box in range(9):
        row0, col0 = (box // 3) * 3, (box % 3) * 3
        cells = [r * 9 + c for r in range(row0, row0 + 3) for c in range(col0, col0 + 3)]
        boxes[box] = [index for index in cells if puzzle[index // 9][index % 9] == 0]
        present = {puzzle[index // 9][index % 9] for index in cells if puzzle[index // 9][index % 9]}
        allowed[box] = [digit for digit in range(1, 10) if digit not in present]

    gene_position = {cell: position for position, cell in enumerate(empty)}
    box_positions = [[gene_position[cell] for cell in group] for group in boxes]
    mutable_boxes = [positions for positions in box_positions if len(positions) > 1]

    active_elapsed = 0.0
    active_segment = time.perf_counter()

    def pause_clock() -> None:
        nonlocal active_elapsed
        active_elapsed += time.perf_counter() - active_segment

    def resume_clock() -> None:
        nonlocal active_segment
        active_segment = time.perf_counter()

    def candidate() -> list[int]:
        genes = [0] * len(empty)
        for box_index, positions in enumerate(box_positions):
            # Each box gets exactly the digits that are absent from its clues.
            digits = allowed[box_index][:]
            random.shuffle(digits)
            for position, value in zip(positions, digits):
                genes[position] = value
        return genes

    def as_grid(genes: list[int]) -> Grid:
        grid = [row[:] for row in puzzle]
        for index, value in zip(empty, genes):
            grid[index // 9][index % 9] = value
        return grid

    def score(genes: list[int]) -> int:
        grid = as_grid(genes)
        row_conflicts = sum(9 - len(set(row)) for row in grid)
        col_conflicts = sum(9 - len({grid[row][col] for row in range(9)}) for col in range(9))
        return row_conflicts + col_conflicts

    population = [candidate() for _ in range(population_size)]
    best = population[0]
    best_score = score(best)
    walker = best[:]
    walker_score = best_score
    generation = 0
    stagnant = 0
    for generation in range(1, max_generations + 1):
        ranked = sorted(((score(genes), genes) for genes in population), key=lambda item: item[0])
        generation_best, generation_genes = ranked[0]
        if generation_best < best_score:
            best_score, best = generation_best, generation_genes[:]
            stagnant = 0
        else:
            stagnant += 1
        # A small annealing walk helps the population escape flat fitness plateaus.
        temperature = max(0.08, 2.5 * (1 - ((generation - 1) % 2500) / 2500))
        for _ in range(10):
            if not mutable_boxes:
                break
            proposal = walker[:]
            positions = random.choice(mutable_boxes)
            first, second = random.sample(positions, 2)
            proposal[first], proposal[second] = proposal[second], proposal[first]
            proposal_score = score(proposal)
            if proposal_score <= walker_score or random.random() < math.exp((walker_score - proposal_score) / temperature):
                walker, walker_score = proposal, proposal_score
            if walker_score < best_score:
                best, best_score = walker[:], walker_score
                stagnant = 0
        if generation % 2500 == 0 and best_score > 0:
            # Restart the annealing chromosome periodically, independent of GA progress.
            walker = candidate()
            walker_score = score(walker)
        best_grid = as_grid(best)
        progress = max(0.0, min(1.0, 1 - best_score / max(1, len(empty) * 2)))
        should_emit = generation % max(1, snapshot_every) == 0 or best_score == 0 or generation == max_generations
        if should_emit:
            pause_clock()
            yield {
                "type": "step",
                "grid": [value for row in best_grid for value in row],
                "changed": empty,
                "attempts": generation * population_size,
                "elapsedMs": active_elapsed * 1000,
                "progress": progress,
                "meta": {"generation": generation, "conflicts": best_score},
            }
            if frame_delay:
                time.sleep(frame_delay)
            resume_clock()
        if best_score == 0:
            break
        next_population = [item[1][:] for item in ranked[:2]]
        weights = [1 / (1 + item[0]) for item in ranked]
        while len(next_population) < population_size:
            parent_a, parent_b = random.choices([item[1] for item in ranked], weights=weights, k=2)
            child = parent_a[:]
            # Cross over whole boxes so every offspring retains valid 3×3 blocks.
            for positions in box_positions:
                if random.random() < 0.5:
                    for position in positions:
                        child[position] = parent_b[position]
            if mutable_boxes and random.random() < mutation_rate:
                positions = random.choice(mutable_boxes)
                first, second = random.sample(positions, 2)
                child[first], child[second] = child[second], child[first]
            next_population.append(child)
        if stagnant >= 2500:
            # Refresh half of the weaker population to escape local minima.
            keep = max(2, population_size // 2)
            next_population = [item[1][:] for item in ranked[:keep]]
            next_population.extend(candidate() for _ in range(population_size - keep))
            stagnant = 0
            walker = candidate()
            walker_score = score(walker)
        population = next_population

    pause_clock()
    final_grid = as_grid(best)
    yield {
        "type": "done",
        "result": {
            "solver": "genetic",
            "solved": best_score == 0,
            "grid": [value for row in final_grid for value in row],
            "timeMs": active_elapsed * 1000,
            "attempts": generation * population_size,
            "complexity": "O(G·P·n)",
            "complexityNote": f"G = {generation}, P = {population_size}, n = {len(empty)}",
            "details": [
                {"label": "générations", "value": f"{generation} / {max_generations}"},
                {"label": "population", "value": str(population_size)},
                {"label": "conflits restants", "value": str(best_score)},
            ],
        },
    }
