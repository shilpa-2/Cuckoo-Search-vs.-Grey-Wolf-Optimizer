"""FastAPI server for Cuckoo Search vs. Grey Wolf Optimizer simulation."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Optional

from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from backend.simulation import BenchmarkKey, SimulationState

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_HTML = BASE_DIR / "frontend" / "index.html"

app = FastAPI(
    title="Cuckoo Search vs. Grey Wolf Optimizer API",
    version="1.0.0",
)

# In-memory simulation sessions keyed by sessionId
_sessions: Dict[str, SimulationState] = {}


def _get_session(session_id: str) -> SimulationState:
    if session_id not in _sessions:
        _sessions[session_id] = SimulationState()
    return _sessions[session_id]


class InitRequest(BaseModel):
    sessionId: str = "default"
    benchmarkKey: BenchmarkKey = "rastrigin"
    nAgents: int = Field(default=25, ge=10, le=60)
    maxIter: int = Field(default=60, ge=20, le=200)
    pa: float = Field(default=0.25, ge=0.05, le=0.60)


class StepRequest(BaseModel):
    sessionId: str = "default"
    pa: Optional[float] = Field(default=None, ge=0.05, le=0.60)


class ConfigRequest(BaseModel):
    sessionId: str = "default"
    pa: Optional[float] = Field(default=None, ge=0.05, le=0.60)


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/", response_class=FileResponse)
def serve_index() -> FileResponse:
    return FileResponse(FRONTEND_HTML)


@app.get("/api/simulation/state")
def get_state(sessionId: str = "default") -> dict:
    sim = _get_session(sessionId)
    return sim.to_dict()


@app.post("/api/simulation/init")
def init_simulation(req: InitRequest) -> dict:
    sim = _get_session(req.sessionId)
    sim.reset(
        benchmark_key=req.benchmarkKey,
        n_agents=req.nAgents,
        max_iter=req.maxIter,
        pa=req.pa,
    )
    return sim.to_dict()


@app.post("/api/simulation/step")
def step_simulation(req: StepRequest) -> dict:
    sim = _get_session(req.sessionId)
    if req.pa is not None:
        sim.pa = req.pa
    sim.step()
    return sim.to_dict()


@app.patch("/api/simulation/config")
def update_config(req: ConfigRequest) -> dict:
    sim = _get_session(req.sessionId)
    if req.pa is not None:
        sim.pa = req.pa
    return sim.to_dict()
