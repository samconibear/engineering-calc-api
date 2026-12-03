# Python Academy Demo

built on FastAPI.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Run

```bash
uvicorn main:app --reload
```

Then open:

- App: http://127.0.0.1:8000/
- API docs: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

## Calculations

List available calculations with `GET /calculations`.

Start a run with `POST /calculations/{name}/runs/{run_name}` and a JSON body of inputs.

Poll `GET /calculations/{name}/runs/{run_name}`.

Example:

```bash
curl -X POST http://127.0.0.1:8000/calculations/heat_diffusion/runs/small \
  -H "Content-Type: application/json" \
  -d '{"grid_size": 50, "iterations": 500}'
curl http://127.0.0.1:8000/calculations/heat_diffusion/runs/small
```

Sample parameters (small values for quick runs):

### `distribution_network_analysis`

```json
{"buses": 500, "time_steps": 24, "tolerance": 1e-6, "max_sweeps": 100, "seed": 1}
```

### `duct_pressure_balancing`

```json
{"junctions_per_side": 10, "max_iterations": 10000, "tolerance": 1e-6, "fan_pressure": 250.0, "seed": 1}
```

### `heat_diffusion`

```json
{"grid_size": 50, "iterations": 500}
```

### `hydraulic_analysis`

```json
{"nodes_per_side": 10, "max_iterations": 5000, "tolerance": 1e-6, "inflow": 0.5, "seed": 1}
```
