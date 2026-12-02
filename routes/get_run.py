import fastapi

from calculations.storage import get_run
from models import RunDetail
from shared import check_name, running

router = fastapi.APIRouter()


@router.get("/calculations/{name}/runs/{run_name}")
def get_calculation_run(name: str, run_name: str) -> RunDetail:
    check_name(name)
    if (name, run_name) in running:
        return RunDetail(status="running")
    run = get_run(name, run_name)
    if not run:
        raise fastapi.HTTPException(404, "No run with this name")
    return run
