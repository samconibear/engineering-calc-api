import fastapi
import pydantic

from calculations.storage import get_run
from models import RunStatus
from shared import CALCULATIONS, check_name, running

router = fastapi.APIRouter()


def run_in_background(name, run_name, inputs):
    run = CALCULATIONS[name][1]
    try:
        run(run_name, inputs)
    finally:
        running.discard((name, run_name))


@router.post("/calculations/{name}/runs/{run_name}", status_code=202)
def start_run(name: str, run_name: str, background_tasks: fastapi.BackgroundTasks,
              body: dict = fastapi.Body(default={})) -> RunStatus:
    check_name(name)
    inputs_model = CALCULATIONS[name][0]
    try:
        inputs = inputs_model(**body)  # validated, with defaults filled in
    except pydantic.ValidationError as e:
        raise fastapi.HTTPException(422, e.errors(include_url=False, include_context=False))
    if (name, run_name) in running:
        return RunStatus(status="running")
    run = get_run(name, run_name)
    if run:
        if run.inputs != inputs.model_dump():
            raise fastapi.HTTPException(409, "Run name already used with different inputs")
        return RunStatus(status="complete")
    running.add((name, run_name))
    background_tasks.add_task(run_in_background, name, run_name, inputs)
    return RunStatus(status="running")
