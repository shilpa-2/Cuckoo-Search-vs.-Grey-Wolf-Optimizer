"""Tests for the CS vs. GWO simulation backend and API."""

from fastapi.testclient import TestClient

from backend.main import app
from backend.simulation import BENCHMARKS, SimulationState


def test_benchmarks_global_minimum():
    for key in ("rastrigin", "ackley", "sphere"):
        val = BENCHMARKS[key].eval_fn(0.0, 0.0)
        assert abs(val) < 1e-12, f"{key} at (0,0) expected 0, got {val}"


def test_simulation_init_and_step():
    import random

    random.seed(42)
    sim = SimulationState(benchmark_key="sphere", n_agents=20, max_iter=30, pa=0.25)
    assert sim.iteration == 0
    assert len(sim.cs_nests) == 20
    assert len(sim.gwo_wolves) == 20

    roles = [w["role"] for w in sim.gwo_wolves]
    assert roles.count("alpha") == 1
    assert roles.count("beta") == 1
    assert roles.count("delta") == 1
    assert roles.count("omega") == 17

    assert sim.step() is True
    assert sim.iteration == 1
    assert len(sim.cs_abandoned) == max(1, int(0.25 * 20))
    assert len(sim.comparison_rows) == 1
    assert sim.comparison_rows[0]["iter"] == 1

    # Run to completion
    for _ in range(29):
        assert sim.step() is True
    assert sim.iteration == 30
    assert sim.step() is False
    assert sim.gwo_param_a == 0.0
    assert sim.gwo_history[-1] <= sim.gwo_history[0]
    assert sim.cs_history[-1] <= sim.cs_history[0]
    assert sim.gwo_best["fitness"] < 0.1
    assert sim.cs_best["fitness"] < 1.0


def test_api_endpoints():
    client = TestClient(app)

    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}

    res = client.get("/")
    assert res.status_code == 200
    assert "🪺" in res.text
    assert "🪹" in res.text
    assert "🐺" in res.text
    assert "👑" in res.text

    session_id = "test-session-1"
    for bench in ("rastrigin", "ackley", "sphere"):
        init_res = client.post(
            "/api/simulation/init",
            json={
                "sessionId": session_id,
                "benchmarkKey": bench,
                "nAgents": 15,
                "maxIter": 40,
                "pa": 0.30,
            },
        )
        assert init_res.status_code == 200
        data = init_res.json()
        assert data["benchmarkKey"] == bench
        assert data["nAgents"] == 15
        assert data["maxIter"] == 40
        assert data["iteration"] == 0

    step_res = client.post(
        "/api/simulation/step",
        json={"sessionId": session_id, "pa": 0.20},
    )
    assert step_res.status_code == 200
    step_data = step_res.json()
    assert step_data["iteration"] == 1
    assert step_data["pa"] == 0.20
    assert len(step_data["comparisonRows"]) == 1

    cfg_res = client.patch(
        "/api/simulation/config",
        json={"sessionId": session_id, "pa": 0.40},
    )
    assert cfg_res.status_code == 200
    assert cfg_res.json()["pa"] == 0.40
