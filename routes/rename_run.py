import fastapi
from pydantic import BaseModel

from calculations.storage import get_run, rename_run
from models import RunStatus
from shared import check_name

router = fastapi.APIRouter()


class RenameRequest(BaseModel):
    new_run_name: str


@router.patch("/calculations/{name}/runs/{run_name}")
def rename_calculation_run(name: str, run_name: str, body: RenameRequest) -> RunStatus:
    check_name(name)
    if not get_run(name, run_name):
        raise fastapi.HTTPException(404, "No run with this name")
    if get_run(name, body.new_run_name):
        raise fastapi.HTTPException(409, "New run name already used")
    rename_run(name, run_name, body.new_run_name)
    return RunStatus(status="complete")
