import fastapi

from calculations import (
    distribution_network_analysis,
    duct_pressure_balancing,
    heat_diffusion,
    hydraulic_analysis,
)

# calculation name -> (its inputs model, function that runs and saves it)
CALCULATIONS = {
    "distribution_network_analysis": (
        distribution_network_analysis.DistributionNetworkAnalysisInputs,
        distribution_network_analysis.run,
    ),
    "duct_pressure_balancing": (
        duct_pressure_balancing.DuctPressureBalancingInputs,
        duct_pressure_balancing.run,
    ),
    "heat_diffusion": (heat_diffusion.HeatDiffusionInputs, heat_diffusion.run),
    "hydraulic_analysis": (hydraulic_analysis.HydraulicAnalysisInputs, hydraulic_analysis.run),
}

running = set()  # (calculation, run_name) of runs still calculating


def check_name(name):
    if name not in CALCULATIONS:
        raise fastapi.HTTPException(404, "Unknown calculation")
