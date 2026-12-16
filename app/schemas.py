from typing import Any

from pydantic import BaseModel, Field


class PrimeRequest(BaseModel):
    numbers: list[int] = Field(..., min_length=1, max_length=1000)


class TaskResponse(BaseModel):
    task_id: str
    status: str
    result: Any | None = None
    error: str | None = None
