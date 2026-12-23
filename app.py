"""Simple Flask backend for Puzzle Master Hub.

This server serves the static HTML/JS/CSS files created earlier and provides
placeholder API endpoints that could be expanded with real puzzle generators.
"""

from flask import Flask, send_from_directory, jsonify
import random

app = Flask(__name__, static_folder="static", template_folder="templates")

# ---------------------------------------------------------------------------
# Routes for static assets
# ---------------------------------------------------------------------------
@app.route('/')
def index():
    """Serve the main page."""
    return send_from_directory(app.template_folder, "index.html")

@app.route('/static/<path:filename>')
def static_files(filename):
    """Serve static files (CSS, JS, images)."""
    return send_from_directory(app.static_folder, filename)

# ---------------------------------------------------------------------------
# Placeholder puzzle APIs – replace with real generators as needed
# ---------------------------------------------------------------------------
@app.route('/api/sudoku')
def api_sudoku():
    """Return a simple 9x9 Sudoku board with zeros for empty cells.
    A real implementation would generate a solvable puzzle.
    """
    board = [[0 for _ in range(9)] for _ in range(9)]
    return jsonify({"board": board})

@app.route('/api/kenken')
def api_kenken():
    """Return a placeholder 4x4 KenKen cage description.
    Real generation would include cages, targets and operations.
    """
    size = 4
    cages = [
        {"cells": [(0, 0), (0, 1)], "target": 6, "op": "+"},
        {"cells": [(0, 2), (1, 2)], "target": 2, "op": "/"},
        {"cells": [(0, 3), (1, 3), (2, 3)], "target": 24, "op": "*"},
        # ... more cages can be added
    ]
    return jsonify({"size": size, "cages": cages})

@app.route('/api/mathmaze')
def api_mathmaze():
    """Return a placeholder 10x10 grid with random walls and a target sum."""
    rows, cols = 10, 10
    grid = [[0 for _ in range(cols)] for _ in range(rows)]
    # Randomly mark some cells as walls (1 = wall)
    for r in range(rows):
        for c in range(cols):
            if random.random() < 0.15:
                grid[r][c] = 1
    target = random.randint(10, 100)
    return jsonify({"grid": grid, "target": target})

@app.route('/api/crossmath')
def api_crossmath():
    """Return a placeholder 3x3 cross-math puzzle with some given numbers."""
    puzzle = [[None, None, None], [None, None, None], [None, None, None]]
    # Provide a few givens for demo purposes
    puzzle[0][0] = 5
    puzzle[1][1] = 7
    puzzle[2][2] = 2
    return jsonify({"puzzle": puzzle})

@app.route('/api/pinball')
def api_pinball():
    """Return placeholder data for the pinball recall game.
    In a full implementation this would include bumpers, start/goal positions, etc.
    """
    data = {
        "width": 500,
        "height": 500,
        "bumpers": []  # client can add bumpers via UI
    }
    return jsonify(data)

# ---------------------------------------------------------------------------
# Run the app
# ---------------------------------------------------------------------------
if __name__ == '__main__':
    # Debug mode is convenient during development; switch to production server for deployment.
    app.run(host='0.0.0.0', port=5000, debug=True)
