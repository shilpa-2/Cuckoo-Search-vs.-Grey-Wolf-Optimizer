# Cuckoo Search vs. Grey Wolf Optimizer — 2D Simulation

An interactive web-based 2D continuous optimization simulation comparing **Cuckoo Search (CS)** and **Grey Wolf Optimizer (GWO)** across classic mathematical benchmark landscapes, featuring nature-inspired emoji agent markers (`🪺`, `🪹`, `🐺`, `👑`) and a Python FastAPI backend.

## 🌐 Live Demo

Experience the interactive simulation here:

[Launch Cuckoo Search vs. Grey Wolf Optimizer](https://cuckoo-gwo-simulation.onrender.com)

The simulation is publicly deployed and can be accessed directly through this link.

## Features

- **Side-by-Side 2D Contour Landscapes**: Real-time visualization of Cuckoo Search nests (`🪺`), abandoned nests (`🪹`), Lévy flight jump arcs, and Grey Wolf Optimizer pack hierarchy (`🐺👑 α`, `🐺 β`, `🐺 δ`, `🐺 ω`) with encircling triangle.
- **Origin ±0.25 Zoom Inset**: 20× micro-view around `(0, 0)` so late-iteration agent clustering remains clearly visible.
- **Interactive Controls**:
  - `Run` / `Pause` / `Resume`, `Step +1`, and `Reset`
  - Benchmark landscape selector (**Rastrigin**, **Ackley**, **Sphere**)
  - Configurable **Max Iterations** (`20–200`), **Agents (N)** (`10–60`), **CS Abandonment Probability (pₐ)** (`0.05–0.60`), and **Speed** (`1–25 iter/s`)
- **Live Analytics**:
  - **Best Fitness per Iteration** convergence chart
  - **Iteration-by-Iteration Comparison Log** comparing CS and GWO best and population mean fitness

## Technologies

- **Backend**: Python 3.10+, FastAPI, Uvicorn, Pydantic
- **Frontend**: HTML5, Tailwind CSS, Vanilla JavaScript, HTML5 Canvas + DOM Emoji Overlay
- **Testing**: Pytest, HTTPX

## Algorithms

### Cuckoo Search (CS)
- Generates new candidate solutions via **Lévy flights** (Mantegna's algorithm, β = 1.5).
- Replaces randomly chosen host nests when a new cuckoo egg achieves better fitness.
- Abandons a fraction `pₐ` of the worst nests each iteration and generates new nests via random walk.

### Grey Wolf Optimizer (GWO)
- Ranks the pack into **Alpha (`α`)**, **Beta (`β`)**, **Delta (`δ`)**, and **Omega (`ω`)** wolves by fitness.
- Updates wolf positions by encircling and converging toward the `α`, `β`, and `δ` leaders as control parameter `a` linearly decreases from `2.00` to `0.00`.

## Benchmark Functions

| Function | Domain | Global Minimum | Formula |
| :--- | :--- | :--- | :--- |
| **Rastrigin** | `[-5.12, 5.12]` | `0` at `(0, 0)` | `f(x,y) = 20 + Σ[xᵢ² − 10cos(2πxᵢ)]` |
| **Ackley** | `[-5, 5]` | `0` at `(0, 0)` | `f(x,y) = −20exp(−0.2√(0.5(x²+y²))) − exp(0.5(cos(2πx)+cos(2πy))) + 20 + e` |
| **Sphere** | `[-5.12, 5.12]` | `0` at `(0, 0)` | `f(x,y) = x² + y²` |

## Project Structure

```text
.
├── backend/
│   ├── __init__.py
│   ├── main.py            # FastAPI server & REST API endpoints
│   └── simulation.py      # CS, GWO, and benchmark math engine
├── frontend/
│   └── index.html         # UI, Canvas contour/emoji renderer, DOM overlay & chart
├── tests/
│   └── test_simulation.py # Unit & FastAPI endpoint tests
├── .gitignore
├── requirements.txt       # Python dependencies
└── README.md
```

## Installation & Execution

1. **Create and activate a virtual environment**:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. **Install dependencies**:

   ```bash
   pip install -r requirements.txt
   ```

3. **Start the application**:

   ```bash
   uvicorn backend.main:app --host 127.0.0.1 --port 8000
   ```

4. **Open in browser**:

   Navigate to **http://127.0.0.1:8000/**.

## Running Tests

```bash
python -m pytest -v tests/test_simulation.py
```

## API Endpoints

- `GET /` — Serves `frontend/index.html`
- `GET /api/health` — Health check
- `POST /api/simulation/init` — Initialize or reset simulation state
- `POST /api/simulation/step` — Advance one iteration for CS and GWO
- `PATCH /api/simulation/config` — Update `pa` abandonment probability live
- `GET /api/simulation/state` — Retrieve current simulation state
