"""
Looped Pipe Network Hydraulic Analysis (Hardy Cross)

Engineering Use:
    Finds the steady-state flow in each pipe of a looped water
    distribution network and the resulting head losses.

Theory:
    Hazen-Williams head loss (SI units):

        h = r * Q * |Q|^0.852,   r = 10.67 * L / (C^1.852 * D^4.871)

    Hardy Cross: for each loop, apply the correction

        dQ = -sum(h) / (1.852 * sum(|h / Q|))

    until all corrections are negligible.  The network is an n x n
    grid of nodes with one inflow corner and one outflow corner.

Why Slow:
    Hardy Cross converges slowly on large looped networks; every
    iteration sweeps every loop.

Repeatable:
    Pipe properties come from a seeded random generator.
"""

import random
import time

from pydantic import BaseModel

from calculations.storage import save_result

HW_EXPONENT = 1.852


class HydraulicAnalysisInputs(BaseModel):
    nodes_per_side: int = 40
    max_iterations: int = 20000
    tolerance: float = 1e-9
    inflow: float = 0.5
    seed: int = 1


def hydraulic_analysis(inputs: HydraulicAnalysisInputs) -> dict:
    """Run the analysis and return the results."""
    n = inputs.nodes_per_side
    rng = random.Random(inputs.seed)

    def pipe_resistance() -> float:
        length = rng.uniform(80, 300)  # m
        diameter = rng.uniform(0.15, 0.4)  # m
        c_hw = rng.uniform(100, 140)
        return 10.67 * length / (c_hw**HW_EXPONENT * diameter**4.871)

    # h[i][j]: pipe from node (i, j) to (i, j+1); v[i][j]: (i, j) to (i+1, j)
    h_r = [[pipe_resistance() for _ in range(n - 1)] for _ in range(n)]
    v_r = [[pipe_resistance() for _ in range(n)] for _ in range(n - 1)]

    # Initial continuity-satisfying flow: along the top row, down the right column
    h_q = [[inputs.inflow if i == 0 else 0.0 for _ in range(n - 1)] for i in range(n)]
    v_q = [[inputs.inflow if j == n - 1 else 0.0 for j in range(n)] for _ in range(n - 1)]

    start = time.perf_counter()

    iterations = 0
    max_correction = float("inf")
    while iterations < inputs.max_iterations and max_correction > inputs.tolerance:
        max_correction = 0.0
        for i in range(n - 1):
            for j in range(n - 1):
                # Clockwise loop: top (+), right (+), bottom (-), left (-)
                qt, qr, qb, ql = h_q[i][j], v_q[i][j + 1], h_q[i + 1][j], v_q[i][j]
                rt, rr, rb, rl = h_r[i][j], v_r[i][j + 1], h_r[i + 1][j], v_r[i][j]
                at, ar, ab, al = abs(qt), abs(qr), abs(qb), abs(ql)
                ht = rt * qt * at**0.852
                hr = rr * qr * ar**0.852
                hb = rb * qb * ab**0.852
                hl = rl * ql * al**0.852
                denom = HW_EXPONENT * (
                    rt * at**0.852 + rr * ar**0.852 + rb * ab**0.852 + rl * al**0.852
                )
                if denom == 0.0:
                    continue
                dq = -(ht + hr - hb - hl) / denom
                h_q[i][j] = qt + dq
                v_q[i][j + 1] = qr + dq
                h_q[i + 1][j] = qb - dq
                v_q[i][j] = ql - dq
                if abs(dq) > max_correction:
                    max_correction = abs(dq)
        iterations += 1

    runtime = time.perf_counter() - start

    # Head loss along the path used for the initial flow equals the inlet-outlet head difference
    head_loss = sum(
        h_r[0][j] * h_q[0][j] * abs(h_q[0][j]) ** 0.852 for j in range(n - 1)
    ) + sum(
        v_r[i][n - 1] * v_q[i][n - 1] * abs(v_q[i][n - 1]) ** 0.852
        for i in range(n - 1)
    )

    return {
        "runtime_seconds": runtime,
        "iterations": iterations,
        "converged": max_correction <= inputs.tolerance,
        "max_correction_m3s": max_correction,
        "inlet_to_outlet_head_loss_m": head_loss,
        "pipes": n * (n - 1) * 2,
        "top_row_flows_m3s": h_q[0],
        "diagonal_flows_m3s": [h_q[i][i] for i in range(n - 1)],
    }


def run(run_name: str, inputs: HydraulicAnalysisInputs) -> dict:
    """Run the calculation with these inputs, save the result under run_name and return it."""
    result = hydraulic_analysis(inputs)
    save_result("hydraulic_analysis", run_name, inputs.model_dump(), result)
    return result


if __name__ == "__main__":
    import json

    print(json.dumps(hydraulic_analysis(HydraulicAnalysisInputs()), indent=2))
