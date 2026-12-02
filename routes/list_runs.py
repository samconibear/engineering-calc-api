import fastapi

from calculations.storage import list_runs
from models import RunSummary
from shared import check_name

router = fastapi.APIRouter()


@router.get("/calculations/{name}/runs")
def list_calculation_runs(name: str) -> list[RunSummary]:
    check_name(name)
    return list_runs(name)
