from typing import Literal

from pydantic import BaseModel


class RunStatus(BaseModel):
    status: Literal["running", "complete"]


class RunSummary(BaseModel):
    run_name: str
    inputs: dict
    created_at: str


class RunDetail(BaseModel):
    status: Literal["running", "complete"]
    inputs: dict | None = None
    result: dict | None = None
    created_at: str | None = None
