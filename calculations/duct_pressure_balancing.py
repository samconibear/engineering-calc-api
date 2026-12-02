"""
HVAC Duct Network Solver (Nonlinear Nodal Pressure Balance)

Engineering Use:
    Finds junction pressures and airflows in a ventilation duct
    network fed by a fan, to check terminal airflow distribution.

Theory:
    Duct pressure loss:   dP = K * Q * |Q|    (Pa, Q in m³/s)
    so                    Q  = sign(dP) * sqrt(|dP| / K)

    Mass conservation at each junction:  sum(Q) = 0.
    Each junction is updated with a Newton step on its own balance
    equation (nonlinear Gauss-Seidel) until the largest flow
    imbalance is below tolerance.

Network:
    n x n grid of junctions joined by ducts; the fan holds the
    corner junction at a fixed pressure and every junction has a
    terminal (diffuser) discharging to atmosphere (0 Pa).

Why Slow:
    Pressure information diffuses across the grid one junction per
    sweep, so thousands of full sweeps are needed.

Repeatable:
    Duct and terminal coefficients come from a seeded generator.
"""

import math
import random
import time

from pydantic import BaseModel

from calculations.storage import save_result

MIN_DP = 0.01  # Pa, flow is linearised below this (standard regularisation near zero flow)


class DuctPressureBalancingInputs(BaseModel):
    junctions_per_side: int = 30
    max_iterations: int = 100000
    tolerance: float = 1e-9
    fan_pressure: float = 250.0
    seed: int = 1


def duct_pressure_balancing(inputs: DuctPressureBalancingInputs) -> dict:
    """Run the balancing and return the results."""
    n = inputs.junctions_per_side
    rng = random.Random(inputs.seed)

    # Neighbour lists: (neighbour index, duct K)
    neighbours = [[] for _ in range(n * n)]
    for i in range(n):
        for j in range(n):
            a = i * n + j
            for b in ((i * n + j + 1) if j + 1 < n else None, ((i + 1) * n + j) if i + 1 < n else None):
                if b is not None:
                    k = rng.uniform(5.0, 40.0)
                    neighbours[a].append((b, k))
                    neighbours[b].append((a, k))
    terminal_k = [rng.uniform(2.0e4, 8.0e4) for _ in range(n * n)]

    pressure = [inputs.fan_pressure * 0.5] * (n * n)
    pressure[0] = inputs.fan_pressure  # fan junction

    def flow(dp: float, k: float) -> float:
        return dp / math.sqrt(k * max(abs(dp), MIN_DP))

    start = time.perf_counter()

    iterations = 0
    max_imbalance = float("inf")
    while iterations < inputs.max_iterations and max_imbalance > inputs.tolerance:
        max_imbalance = 0.0
        for node in range(1, n * n):
            p = pressure[node]
            imbalance = -flow(p, terminal_k[node])
            slope = -1.0 / (2.0 * math.sqrt(terminal_k[node] * max(abs(p), MIN_DP)))
            for other, k in neighbours[node]:
                dp = pressure[other] - p
                imbalance += flow(dp, k)
                slope -= 1.0 / (2.0 * math.sqrt(k * max(abs(dp), MIN_DP)))
            pressure[node] = p - imbalance / slope
            if abs(imbalance) > max_imbalance:
                max_imbalance = abs(imbalance)
        iterations += 1

    runtime = time.perf_counter() - start

    terminal_flows = [
        flow(pressure[m], terminal_k[m]) for m in range(n * n)
    ]
    fan_flow = flow(inputs.fan_pressure, terminal_k[0]) + sum(
        flow(inputs.fan_pressure - pressure[o], k) for o, k in neighbours[0]
    )

    return {
        "runtime_seconds": runtime,
        "iterations": iterations,
        "converged": max_imbalance <= inputs.tolerance,
        "max_flow_imbalance_m3s": max_imbalance,
        "fan_flow_m3s": fan_flow,
        "total_terminal_flow_m3s": sum(terminal_flows),
        "min_terminal_flow_m3s": min(terminal_flows),
        "max_terminal_flow_m3s": max(terminal_flows),
        "diagonal_pressures_pa": [pressure[i * n + i] for i in range(n)],
    }


def run(run_name: str, inputs: DuctPressureBalancingInputs) -> dict:
    """Run the calculation with these inputs, save the result under run_name and return it."""
    result = duct_pressure_balancing(inputs)
    save_result("duct_pressure_balancing", run_name, inputs.model_dump(), result)
    return result


if __name__ == "__main__":
    import json

    print(json.dumps(duct_pressure_balancing(DuctPressureBalancingInputs()), indent=2))
