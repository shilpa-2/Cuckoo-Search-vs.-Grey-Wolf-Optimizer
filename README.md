# 🪺 Cuckoo Search vs. Grey Wolf Optimizer — 2D Simulation

An interactive, web-based **2D continuous optimization simulation** that compares two nature-inspired metaheuristic algorithms: **Cuckoo Search (CS)** and **Grey Wolf Optimizer (GWO)** across classic mathematical benchmark functions.

The simulation provides real-time visualization of agent movements, optimization progress, convergence behavior, and performance comparisons through interactive contour landscapes and live analytics.

## 🌐 Live Demo

**[Launch Cuckoo Search vs. Grey Wolf Optimizer](https://cuckoo-gwo-simulation.onrender.com)**

The application is publicly deployed and accessible directly through your browser.

## ✨ Features

### 1. Side-by-Side 2D Visualization
- Real-time contour landscape visualization for both optimization algorithms.
- Cuckoo Search nest markers (`🪺`) and abandoned nest markers (`🪹`).
- Visualization of Lévy flight jump arcs.
- Grey Wolf Optimizer pack hierarchy:
  - `🐺👑` Alpha (α)
  - `🐺` Beta (β)
  - `🐺` Delta (δ)
  - `🐺` Omega (ω)
- Encircling triangle representing the influence of the three leading wolves.
- Origin ±0.25 zoom inset providing a 20× micro-view of agent clustering near the global optimum.

### 2. Interactive Simulation Controls

| Control | Description |
|---|---|
| Run | Start the simulation |
| Pause | Temporarily stop the simulation |
| Resume | Continue a paused simulation |
| Step +1 | Advance by one iteration |
| Reset | Reinitialize the simulation |

### 3. Configurable Parameters

Users can experiment with different optimization settings:

| Parameter | Available Range |
|---|---|
| Benchmark Function | Rastrigin, Ackley, Sphere |
| Maximum Iterations | 20–200 |
| Number of Agents (N) | 10–60 |
| CS Abandonment Probability (pₐ) | 0.05–0.60 |
| Simulation Speed | 1–25 iterations/second |

### 4. Live Performance Analytics

- **Best Fitness per Iteration:** Tracks the convergence of both algorithms.
- **Iteration-by-Iteration Comparison Log:** Displays the best and population mean fitness values for CS and GWO.
- **Real-Time Updates:** Analytics refresh as the simulation progresses.

## 🧠 Algorithms Implemented

### 1. Cuckoo Search (CS)

Cuckoo Search is a nature-inspired optimization algorithm based on the brood parasitism behavior of cuckoo birds.

The implementation includes:

- **Lévy Flights:** Generates new candidate solutions using Mantegna's algorithm with β = 1.5.
- **Nest Replacement:** A cuckoo egg replaces a randomly selected host nest when it provides a better fitness value.
- **Abandonment Mechanism:** A fraction of the worst nests is abandoned according to the abandonment probability (pₐ).
- **Random Walk:** New nests are generated to replace abandoned solutions.

### 2. Grey Wolf Optimizer (GWO)

Grey Wolf Optimizer is inspired by the social hierarchy and hunting behavior of grey wolves.

The implementation includes:

- **Alpha (α):** The best candidate solution.
- **Beta (β):** The second-best candidate solution.
- **Delta (δ):** The third-best candidate solution.
- **Omega (ω):** The remaining candidate solutions.

The wolves update their positions by considering the influence of the three leading wolves.

The control parameter **a** decreases linearly from 2.00 to 0.00, balancing exploration and exploitation throughout the optimization process.

## 📊 Benchmark Functions

The simulation evaluates both algorithms using three standard mathematical benchmark functions.

| Benchmark | Search Domain | Global Minimum |
|---|---|---|
| Rastrigin | [-5.12, 5.12] | 0 at (0, 0) |
| Ackley | [-5, 5] | 0 at (0, 0) |
| Sphere | [-5.12, 5.12] | 0 at (0, 0) |

### Mathematical Formulations

**1. Rastrigin Function**

\[
f(x,y)=20+x^2+y^2-10[\cos(2\pi x)+\cos(2\pi y)]
\]

**2. Ackley Function**

\[
\begin{aligned}
f(x,y)={}&-20e^{-0.2\sqrt{0.5(x^2+y^2)}}\\
&-e^{0.5[\cos(2\pi x)+\cos(2\pi y)]}\\
&+20+e
\end{aligned}
\]

**3. Sphere Function**

\[
f(x,y)=x^2+y^2
\]

All three functions have their global minimum at the origin, (0, 0), with an optimal fitness value of 0.

## 🛠️ Technologies Used

| Component | Technologies |
|---|---|
| Backend | Python 3.10+, FastAPI, Uvicorn, Pydantic |
| Frontend | HTML5, Tailwind CSS, Vanilla JavaScript |
| Visualization | HTML5 Canvas, DOM Emoji Overlay |
| Testing | Pytest, HTTPX |
| Communication | REST API |

## 📁 Project Structure

```text
.
├── backend/
│   ├── __init__.py
│   ├── main.py             # FastAPI server and REST API endpoints
│   └── simulation.py       # CS, GWO, and benchmark functions
│
├── frontend/
│   └── index.html          # User interface, visualization, and analytics
│
├── tests/
│   └── test_simulation.py  # Unit and API endpoint tests
│
├── .gitignore
├── requirements.txt        # Python dependencies
└── README.md
```

## 🚀 Installation and Execution

Follow these steps to run the simulation locally.

### Prerequisites

- Python 3.10 or later
- pip package manager
- Git

### 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd <YOUR_PROJECT_DIRECTORY>
```

### 2. Create a Virtual Environment

**Windows (PowerShell):**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the Backend Server

```bash
uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

### 5. Open the Application

Navigate to the following URL in your web browser:

**http://127.0.0.1:8000/**

The interactive simulation will be available through the browser.

## 🧪 Running Tests

The project includes automated tests for the optimization algorithms and FastAPI endpoints.

Run the test suite using:

```bash
python -m pytest -v tests/test_simulation.py
```

## 🔌 API Endpoints

The FastAPI backend exposes the following REST API endpoints:

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Serves the frontend application |
| GET | `/api/health` | Checks backend health |
| POST | `/api/simulation/init` | Initializes or resets simulation state |
| POST | `/api/simulation/step` | Advances CS and GWO by one iteration |
| PATCH | `/api/simulation/config` | Updates the CS abandonment probability (pₐ) |
| GET | `/api/simulation/state` | Retrieves the current simulation state |

## 🎯 Project Objective

The primary objective of this project is to implement and visually compare two nature-inspired metaheuristic optimization algorithms under different benchmark landscapes.

Through interactive simulations and performance analytics, users can observe how Cuckoo Search and Grey Wolf Optimizer explore the search space, converge toward optimal solutions, and respond to changes in algorithm parameters.

The project provides an intuitive way to understand the working principles of nature-inspired optimization techniques through practical experimentation and visualization.

---

**Developed using Python, FastAPI, HTML5, and JavaScript.**
