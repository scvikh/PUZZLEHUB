# Puzzle Master Hub

An interactive web hub featuring a collection of classic puzzles:
- Sudoku
- KenKen
- Math Maze
- Cross Math
- Pinball Recall

## Project structure
```
LAUC Project/
├─ app.py                # Flask backend
├─ requirements.txt      # Python dependencies
├─ templates/
│   └─ index.html        # Main HTML page
├─ static/
│   ├─ style.css         # CSS styles (dark/light theme support)
│   └─ app.js            # Front‑end interactivity and placeholder puzzle logic
└─ README.md             # This file
```

## Setup & run (Windows)
1. **Create a virtual environment**
   ```bash
   python -m venv venv
   .\venv\Scripts\activate
   ```
2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```
3. **Start the server**
   ```bash
   python app.py
   ```
   The app will be available at `http://127.0.0.1:5000/`.

## Development notes
- The front‑end currently contains placeholder puzzle generators. You can replace the stub functions in `static/app.js` with real algorithms or call the Flask API endpoints (e.g., `/api/sudoku`).
- To add more puzzles, create new views in `index.html`, corresponding CSS, and JavaScript logic, then expose any needed data via new Flask routes.
- The site supports a dark theme by default and a light theme via `document.documentElement.setAttribute('theme', 'light')`.

Enjoy solving puzzles!