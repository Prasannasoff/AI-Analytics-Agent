from typing import Any, Literal
from pydantic import BaseModel, ConfigDict


class AnalyticsResponse(BaseModel):

    model_config = ConfigDict(extra="forbid")

    answer: str
    response_type: Literal[
        "text",
        "list",
        "comparison",
        "table",
        "summary"
    ]
    data: Any