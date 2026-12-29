from typing import Literal
from pydantic import BaseModel, ConfigDict


class AnalyticsLLMResponse(BaseModel):

    model_config = ConfigDict(extra="forbid")

    answer: str
    response_type: Literal[
        "text",
        "list",
        "comparison",
        "table",
        "summary"
    ]
