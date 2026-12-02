"""
Radial Distribution Feeder Load Flow (Backward/Forward Sweep)

Engineering Use:
    Computes bus voltages, voltage drop and cable losses in a radial
    LV distribution system (commercial buildings, data centres,
    hospitals, industrial sites) over a daily load profile.

Theory:
    Per-phase equivalent, constant-power loads S = P + jQ.

    Backward sweep:  branch current  I = conj(S / V) + sum(child currents)
    Forward sweep:   V_child = V_parent - Z * I
    Cable loss:      P_loss = |I|² * R

    Repeated until the largest voltage change is below tolerance.

Why Slow:
    Thousands of buses, one full load flow (many sweeps) per
    time step of the load profile.

Repeatable:
    Network and loads come from a seeded random generator.
"""

import math
import random
import time

from pydantic import BaseModel

from calculations.storage import save_result

V_SOURCE = 6350.9  # per-phase voltage of an 11 kV system


class DistributionNetworkAnalysisInputs(BaseModel):
    buses: int = 20000
    time_steps: int = 96
    tolerance: float = 1e-9
    max_sweeps: int = 200
    seed: int = 1


def distribution_network_analysis(inputs: DistributionNetworkAnalysisInputs) -> dict:
    """Run the analysis and return the results."""
    rng = random.Random(inputs.seed)

    # Bus 0 is the source; every other bus hangs off an earlier bus, so
    # index order is a valid forward sweep order.
    parent = [0] * inputs.buses
    z = [0j] * inputs.buses  # impedance of the cable feeding the bus, ohm
    base_load = [0j] * inputs.buses  # VA per phase
    for i in range(1, inputs.buses):
        parent[i] = rng.randrange(max(0, i - 1000), i)
        length_km = rng.uniform(0.05, 0.4)
        z[i] = complex(0.25 * length_km, 0.12 * length_km)
        p = rng.uniform(500.0, 3000.0)
        base_load[i] = complex(p, p * 0.4843)  # pf 0.9 lagging

    worst_voltage_pu = [0.0] * inputs.time_steps
    total_losses_w = [0.0] * inputs.time_steps
    total_sweeps = 0

    start = time.perf_counter()

    for t in range(inputs.time_steps):
        # Daily profile: 0.45 .. 1.0, peaking mid-afternoon
        scale = 0.725 + 0.275 * math.sin(2 * math.pi * (t / inputs.time_steps - 0.4))
        s = [load * scale for load in base_load]
        v = [complex(V_SOURCE, 0.0)] * inputs.buses
        branch_i = [0j] * inputs.buses

        for _ in range(inputs.max_sweeps):
            total_sweeps += 1
            branch_i = [(s[k] / v[k]).conjugate() for k in range(inputs.buses)]
            for k in range(inputs.buses - 1, 0, -1):
                branch_i[parent[k]] += branch_i[k]
            max_change = 0.0
            for k in range(1, inputs.buses):
                new_v = v[parent[k]] - z[k] * branch_i[k]
                change = abs(new_v - v[k])
                if change > max_change:
                    max_change = change
                v[k] = new_v
            if max_change < inputs.tolerance:
                break

        worst_voltage_pu[t] = min(abs(x) for x in v[1:]) / V_SOURCE
        total_losses_w[t] = 3 * sum(
            abs(branch_i[k]) ** 2 * z[k].real for k in range(1, inputs.buses)
        )

    runtime = time.perf_counter() - start

    return {
        "runtime_seconds": runtime,
        "total_sweeps": total_sweeps,
        "min_voltage_pu_per_step": worst_voltage_pu,
        "three_phase_loss_w_per_step": total_losses_w,
        "energy_loss_kwh": sum(total_losses_w) / 1000 * (24 / inputs.time_steps),
    }


def run(run_name: str, inputs: DistributionNetworkAnalysisInputs) -> dict:
    """Run the calculation with these inputs, save the result under run_name and return it."""
    result = distribution_network_analysis(inputs)
    save_result("distribution_network_analysis", run_name, inputs.model_dump(), result)
    return result


if __name__ == "__main__":
    import json

    print(json.dumps(distribution_network_analysis(DistributionNetworkAnalysisInputs()), indent=2))
