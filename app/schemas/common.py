from typing import Any

from pydantic import BaseModel, Field


class ErrorResponse(BaseModel):
    success: bool = False
    message: str
    errors: list[Any] = Field(default_factory=list)


class MessageResponse(BaseModel):
    success: bool = True
    message: str
