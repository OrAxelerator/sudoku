"""Flask API pour la génération de grilles et le streaming des solveurs."""

from __future__ import annotations

import json
import sys
import uuid
from pathlib import Path

from flask import Flask, Response, jsonify, request, stream_with_context

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from main import generate_random_board_unique  # noqa: E402
from backend.solvers import brute_force_events, genetic_events, mrv_events  # noqa: E402

app = Flask(__name__)
CLUES = {"facile": 45, "moyen": 36, "difficile": 28}
DIFFICULTY_LEVELS = {"facile": 1, "moyen": 2, "difficile": 3}


@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "backend": "flask"})


@app.post("/api/grid")
def new_grid():
    payload = request.get_json(silent=True) or {}
    difficulty = payload.get("difficulty", "moyen")
    if difficulty not in CLUES:
        return jsonify({"error": "Difficulté inconnue."}), 400
    grid = generate_random_board_unique(difficulty=DIFFICULTY_LEVELS[difficulty])
    return jsonify({
        "id": str(uuid.uuid4()),
        "difficulty": difficulty,
        "givens": sum(value != 0 for row in grid for value in row),
        "cells": [value for row in grid for value in row],
    })


@app.post("/api/solve")
def solve():
    payload = request.get_json(silent=True) or {}
    solver = payload.get("solver")
    if solver not in {"bruteforce", "genetic", "mrv"}:
        return jsonify({"error": "Solveur inconnu."}), 400
    cells = payload.get("cells")
    if not isinstance(cells, list) or len(cells) != 81:
        return jsonify({"error": "La grille doit contenir exactement 81 cases."}), 400
    grid = [cells[row * 9:(row + 1) * 9] for row in range(9)]
    speed = payload.get("speed", 1)
    try:
        speed = max(0.25, min(5.0, float(speed)))
    except (TypeError, ValueError):
        speed = 1.0
    try:
        event_stream = {
            "bruteforce": lambda: brute_force_events(grid, frame_delay=0.015 / speed),
            "genetic": lambda: genetic_events(grid, frame_delay=0.012 / speed),
            "mrv": lambda: mrv_events(grid, frame_delay=0.015 / speed),
        }[solver]()
        # Valide la grille avant d'envoyer les en-têtes de streaming.
        first = next(event_stream)
    except ValueError as error:
        return jsonify({"error": str(error)}), 400
    except StopIteration:
        return jsonify({"error": "Résolution interrompue."}), 500

    def stream():
        yield json.dumps(first, ensure_ascii=False) + "\n"
        for event in event_stream:
            yield json.dumps(event, ensure_ascii=False) + "\n"

    return Response(stream_with_context(stream()), mimetype="application/x-ndjson")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, threaded=True, debug=True)
