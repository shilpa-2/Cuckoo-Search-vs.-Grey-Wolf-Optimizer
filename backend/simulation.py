"""Simulation engine for Cuckoo Search (CS) vs. Grey Wolf Optimizer (GWO).

Mathematically faithful Python implementation of the 2D continuous minimization
algorithms and benchmark landscapes.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Literal, Tuple

BenchmarkKey = Literal["rastrigin", "ackley", "sphere"]


@dataclass(frozen=True)
class BenchmarkSpec:
    key: BenchmarkKey
    name: str
    domain: Tuple[float, float]
    formula: str
    eval_fn: Callable[[float, float], float]


def _eval_rastrigin(x: float, y: float) -> float:
    return (
        20.0
        + (x * x - 10.0 * math.cos(2.0 * math.pi * x))
        + (y * y - 10.0 * math.cos(2.0 * math.pi * y))
    )


def _eval_ackley(x: float, y: float) -> float:
    term1 = -20.0 * math.exp(-0.2 * math.sqrt(0.5 * (x * x + y * y)))
    term2 = -math.exp(0.5 * (math.cos(2.0 * math.pi * x) + math.cos(2.0 * math.pi * y)))
    return term1 + term2 + 20.0 + math.e


def _eval_sphere(x: float, y: float) -> float:
    return x * x + y * y


BENCHMARKS: Dict[BenchmarkKey, BenchmarkSpec] = {
    "rastrigin": BenchmarkSpec(
        key="rastrigin",
        name="Rastrigin",
        domain=(-5.12, 5.12),
        formula="f(x,y) = 20 + Σ[xᵢ² − 10cos(2πxᵢ)]",
        eval_fn=_eval_rastrigin,
    ),
    "ackley": BenchmarkSpec(
        key="ackley",
        name="Ackley",
        domain=(-5.0, 5.0),
        formula="f(x,y) = −20exp(−0.2√(0.5(x²+y²))) − exp(0.5(cos(2πx)+cos(2πy))) + 20 + e",
        eval_fn=_eval_ackley,
    ),
    "sphere": BenchmarkSpec(
        key="sphere",
        name="Sphere",
        domain=(-5.12, 5.12),
        formula="f(x,y) = x² + y²",
        eval_fn=_eval_sphere,
    ),
}


def levy_step(beta: float = 1.5) -> float:
    """Mantegna's algorithm for Lévy flight step size."""
    num = math.gamma(1.0 + beta) * math.sin((math.pi * beta) / 2.0)
    den = math.gamma((1.0 + beta) / 2.0) * beta * (2.0 ** ((beta - 1.0) / 2.0))
    sigma_u = abs(num / den) ** (1.0 / beta)
    u = random.gauss(0.0, 1.0) * sigma_u
    v = random.gauss(0.0, 1.0)
    while v == 0.0:
        v = random.gauss(0.0, 1.0)
    return u / (abs(v) ** (1.0 / beta))


@dataclass
class SimulationState:
    benchmark_key: BenchmarkKey = "rastrigin"
    n_agents: int = 25
    max_iter: int = 60
    pa: float = 0.25
    iteration: int = 0
    cs_nests: List[dict] = field(default_factory=list)
    cs_jumps: List[dict] = field(default_factory=list)
    cs_abandoned: List[dict] = field(default_factory=list)
    cs_best: dict = field(default_factory=lambda: {"x": 0.0, "y": 0.0, "fitness": math.inf})
    cs_mean: float = 0.0
    cs_history: List[float] = field(default_factory=list)
    gwo_wolves: List[dict] = field(default_factory=list)
    gwo_alpha: dict = field(default_factory=lambda: {"x": 0.0, "y": 0.0, "fitness": math.inf})
    gwo_beta: dict = field(default_factory=lambda: {"x": 0.0, "y": 0.0, "fitness": math.inf})
    gwo_delta: dict = field(default_factory=lambda: {"x": 0.0, "y": 0.0, "fitness": math.inf})
    gwo_param_a: float = 2.0
    gwo_best: dict = field(default_factory=lambda: {"x": 0.0, "y": 0.0, "fitness": math.inf})
    gwo_mean: float = 0.0
    gwo_history: List[float] = field(default_factory=list)
    comparison_rows: List[dict] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.cs_nests or not self.gwo_wolves:
            self.reset()

    def clip(self, val: float) -> float:
        min_d, max_d = BENCHMARKS[self.benchmark_key].domain
        return max(min_d, min(max_d, val))

    def evaluate(self, x: float, y: float) -> float:
        return BENCHMARKS[self.benchmark_key].eval_fn(x, y)

    @staticmethod
    def _compute_mean(items: List[dict]) -> float:
        if not items:
            return 0.0
        return sum(item["fitness"] for item in items) / len(items)

    def reset(
        self,
        benchmark_key: BenchmarkKey | None = None,
        n_agents: int | None = None,
        max_iter: int | None = None,
        pa: float | None = None,
    ) -> None:
        if benchmark_key is not None:
            self.benchmark_key = benchmark_key
        if n_agents is not None:
            self.n_agents = max(10, min(60, int(n_agents)))
        if max_iter is not None:
            self.max_iter = max(20, min(200, int(max_iter)))
        if pa is not None:
            self.pa = max(0.05, min(0.60, float(pa)))

        min_d, max_d = BENCHMARKS[self.benchmark_key].domain
        n = self.n_agents
        self.iteration = 0
        self.comparison_rows = []

        # Initialize CS nests
        nests: List[dict] = []
        cs_best = {"x": 0.0, "y": 0.0, "fitness": math.inf}
        for _ in range(n):
            x = random.uniform(min_d, max_d)
            y = random.uniform(min_d, max_d)
            fitness = self.evaluate(x, y)
            nests.append({"x": x, "y": y, "fitness": fitness})
            if fitness < cs_best["fitness"]:
                cs_best = {"x": x, "y": y, "fitness": fitness}

        self.cs_nests = nests
        self.cs_jumps = []
        self.cs_abandoned = []
        self.cs_best = cs_best
        self.cs_mean = self._compute_mean(nests)
        self.cs_history = [cs_best["fitness"]]

        # Initialize GWO wolves
        wolves: List[dict] = []
        for _ in range(n):
            x = random.uniform(min_d, max_d)
            y = random.uniform(min_d, max_d)
            fitness = self.evaluate(x, y)
            wolves.append({"x": x, "y": y, "fitness": fitness, "role": "omega"})

        self.gwo_wolves = wolves
        self.gwo_param_a = 2.0
        self.gwo_best = {"x": 0.0, "y": 0.0, "fitness": math.inf}
        self._rank_wolves()
        self.gwo_mean = self._compute_mean(wolves)
        self.gwo_history = [self.gwo_best["fitness"]]

    def _rank_wolves(self) -> None:
        sorted_wolves = sorted(self.gwo_wolves, key=lambda w: w["fitness"])
        self.gwo_alpha = dict(sorted_wolves[0])
        self.gwo_beta = dict(sorted_wolves[1] if len(sorted_wolves) > 1 else sorted_wolves[0])
        self.gwo_delta = dict(
            sorted_wolves[2]
            if len(sorted_wolves) > 2
            else (sorted_wolves[1] if len(sorted_wolves) > 1 else sorted_wolves[0])
        )

        if sorted_wolves[0]["fitness"] < self.gwo_best["fitness"]:
            self.gwo_best = {
                "x": sorted_wolves[0]["x"],
                "y": sorted_wolves[0]["y"],
                "fitness": sorted_wolves[0]["fitness"],
            }

        for w in self.gwo_wolves:
            w["role"] = "omega"
        if len(sorted_wolves) > 0:
            sorted_wolves[0]["role"] = "alpha"
        if len(sorted_wolves) > 1:
            sorted_wolves[1]["role"] = "beta"
        if len(sorted_wolves) > 2:
            sorted_wolves[2]["role"] = "delta"

    def _step_cs(self) -> None:
        min_d, max_d = BENCHMARKS[self.benchmark_key].domain
        span = max_d - min_d
        n = self.n_agents
        jumps: List[dict] = []
        abandoned: List[dict] = []

        for i in range(n):
            nest = self.cs_nests[i]
            dx_diff = nest["x"] - self.cs_best["x"]
            if dx_diff == 0.0:
                dx_diff = random.uniform(-0.1 * span, 0.1 * span)
            dy_diff = nest["y"] - self.cs_best["y"]
            if dy_diff == 0.0:
                dy_diff = random.uniform(-0.1 * span, 0.1 * span)

            step_x = 0.025 * levy_step(1.5) * dx_diff
            step_y = 0.025 * levy_step(1.5) * dy_diff
            cand_x = self.clip(nest["x"] + step_x)
            cand_y = self.clip(nest["y"] + step_y)
            f_cand = self.evaluate(cand_x, cand_y)

            j_idx = random.randrange(n)
            if f_cand < self.cs_nests[j_idx]["fitness"]:
                jumps.append(
                    {
                        "fromX": nest["x"],
                        "fromY": nest["y"],
                        "toX": cand_x,
                        "toY": cand_y,
                    }
                )
                self.cs_nests[j_idx]["x"] = cand_x
                self.cs_nests[j_idx]["y"] = cand_y
                self.cs_nests[j_idx]["fitness"] = f_cand

        # Abandon fraction pa of worse nests
        order = sorted(
            range(n),
            key=lambda idx: self.cs_nests[idx]["fitness"],
            reverse=True,
        )
        abandon_count = max(1, int(math.floor(self.pa * n)))

        for k in range(abandon_count):
            idx = order[k]
            abandoned.append({"x": self.cs_nests[idx]["x"], "y": self.cs_nests[idx]["y"]})
            r1 = self.cs_nests[random.randrange(n)]
            r2 = self.cs_nests[random.randrange(n)]
            next_x = self.clip(self.cs_nests[idx]["x"] + random.random() * (r1["x"] - r2["x"]))
            next_y = self.clip(self.cs_nests[idx]["y"] + random.random() * (r1["y"] - r2["y"]))
            self.cs_nests[idx]["x"] = next_x
            self.cs_nests[idx]["y"] = next_y
            self.cs_nests[idx]["fitness"] = self.evaluate(next_x, next_y)

        for item in self.cs_nests:
            if item["fitness"] < self.cs_best["fitness"]:
                self.cs_best = {"x": item["x"], "y": item["y"], "fitness": item["fitness"]}

        self.cs_jumps = jumps[-16:]
        self.cs_abandoned = abandoned
        self.cs_mean = self._compute_mean(self.cs_nests)
        self.cs_history.append(self.cs_best["fitness"])

    def _step_gwo(self) -> None:
        n = self.n_agents
        a = max(0.0, 2.0 * (1.0 - self.iteration / max(self.max_iter - 1, 1)))
        self.gwo_param_a = a

        leaders = [self.gwo_alpha, self.gwo_beta, self.gwo_delta]

        for i in range(n):
            w = self.gwo_wolves[i]
            sum_x = 0.0
            sum_y = 0.0

            for leader in leaders:
                a1 = 2.0 * a * random.random() - a
                c1 = 2.0 * random.random()
                d1x = abs(c1 * leader["x"] - w["x"])
                sum_x += leader["x"] - a1 * d1x

                a2 = 2.0 * a * random.random() - a
                c2 = 2.0 * random.random()
                d2y = abs(c2 * leader["y"] - w["y"])
                sum_y += leader["y"] - a2 * d2y

            w["x"] = self.clip(sum_x / 3.0)
            w["y"] = self.clip(sum_y / 3.0)
            w["fitness"] = self.evaluate(w["x"], w["y"])

        self._rank_wolves()
        self.gwo_mean = self._compute_mean(self.gwo_wolves)
        self.gwo_history.append(self.gwo_best["fitness"])

    def step(self) -> bool:
        """Advance one iteration. Returns True if stepped, False if already at max_iter."""
        if self.iteration >= self.max_iter:
            return False

        self.iteration += 1
        self._step_cs()
        self._step_gwo()

        cs_best = self.cs_best["fitness"]
        gwo_best = self.gwo_best["fitness"]
        diff = abs(cs_best - gwo_best)
        better = "Tie" if diff < 1e-6 else ("CS" if cs_best < gwo_best else "GWO")

        self.comparison_rows.insert(
            0,
            {
                "iter": self.iteration,
                "csBest": cs_best,
                "csMean": self.cs_mean,
                "gwoBest": gwo_best,
                "gwoMean": self.gwo_mean,
                "better": better,
            },
        )
        return True

    def to_dict(self) -> dict:
        bench = BENCHMARKS[self.benchmark_key]
        return {
            "benchmarkKey": self.benchmark_key,
            "benchmark": {
                "key": bench.key,
                "name": bench.name,
                "domain": list(bench.domain),
                "formula": bench.formula,
            },
            "nAgents": self.n_agents,
            "maxIter": self.max_iter,
            "pa": self.pa,
            "iteration": self.iteration,
            "completed": self.iteration >= self.max_iter,
            "cs": {
                "nests": self.cs_nests,
                "jumps": self.cs_jumps,
                "abandoned": self.cs_abandoned,
                "best": self.cs_best,
                "mean": self.cs_mean,
                "history": self.cs_history,
            },
            "gwo": {
                "wolves": self.gwo_wolves,
                "alpha": self.gwo_alpha,
                "beta": self.gwo_beta,
                "delta": self.gwo_delta,
                "paramA": self.gwo_param_a,
                "best": self.gwo_best,
                "mean": self.gwo_mean,
                "history": self.gwo_history,
            },
            "comparisonRows": self.comparison_rows,
        }
