import fastapi

from shared import CALCULATIONS

router = fastapi.APIRouter()


@router.get("/calculations")
def list_calculations() -> list[str]:
    return list(CALCULATIONS)
