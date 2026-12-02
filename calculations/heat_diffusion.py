"""
Transient 2D Heat Conduction in a Concrete Slab

Engineering Use:
    Predicts the temperature field in a concrete slab cross-section
    (e.g. fire exposure or a heating element embedded in the slab).

Theory:
    2D heat equation, solved with the explicit finite-difference
    (FTCS) scheme:

        dT/dt = alpha * (d²T/dx² + d²T/dy²)

    Stability requires  alpha * dt / dx² <= 0.25.  The time step is
    derived from that limit, so the run is always stable.

Boundaries:
    - A heated patch in the centre is held at a fixed temperature.
    - The slab edges are held at the ambient temperature.

Why Slow:
    Every cell is updated at every time step (grid_size² x iterations).

Repeatable:
    Fully deterministic, no random input.
"""

import time

from pydantic import BaseModel

from calculations.storage import save_result

ALPHA = 1.0e-6  # thermal diffusivity of concrete, m²/s
AMBIENT_C = 20.0
SOURCE_C = 300.0
SLAB_SIZE_M = 2.0
FOURIER_LIMIT = 0.2  # < 0.25 stability limit


class HeatDiffusionInputs(BaseModel):
    grid_size: int = 200
    iterations: int = 2000


def heat_diffusion(inputs: HeatDiffusionInputs) -> dict:
    """Run the simulation and return the results."""
    dx = SLAB_SIZE_M / (inputs.grid_size - 1)
    dt = FOURIER_LIMIT * dx * dx / ALPHA
    r = ALPHA * dt / (dx * dx)

    grid = [[AMBIENT_C] * inputs.grid_size for _ in range(inputs.grid_size)]
    c = inputs.grid_size // 2
    source = [(y, x) for y in range(c - 2, c + 3) for x in range(c - 2, c + 3)]
    for y, x in source:
        grid[y][x] = SOURCE_C

    start = time.perf_counter()

    new_grid = [row[:] for row in grid]
    for _ in range(inputs.iterations):
        for y in range(1, inputs.grid_size - 1):
            up, row, down = grid[y - 1], grid[y], grid[y + 1]
            out = new_grid[y]
            for x in range(1, inputs.grid_size - 1):
                out[x] = row[x] + r * (
                    down[x] + up[x] + row[x + 1] + row[x - 1] - 4 * row[x]
                )
        for y, x in source:
            new_grid[y][x] = SOURCE_C
        grid, new_grid = new_grid, grid

    runtime = time.perf_counter() - start

    return {
        "runtime_seconds": runtime,
        "simulated_time_s": inputs.iterations * dt,
        "time_step_s": dt,
        "total_heat_content_c_sum": sum(map(sum, grid)),
        "max_temperature_c": max(map(max, grid)),
        "temperature_profile_c": grid[c][c : c + 40],
    }


def run(run_name: str, inputs: HeatDiffusionInputs) -> dict:
    """Run the calculation with these inputs, save the result under run_name and return it."""
    result = heat_diffusion(inputs)
    save_result("heat_diffusion", run_name, inputs.model_dump(), result)
    return result


if __name__ == "__main__":
    import json

    print(json.dumps(heat_diffusion(HeatDiffusionInputs()), indent=2))
