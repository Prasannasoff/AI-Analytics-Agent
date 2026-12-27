from typing import Literal, Any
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
    data: list[dict[str, Any]] | None = None


class QueryResponse(BaseModel):
    question: str
    thread_id: str
    generated_sql: str
    results: dict[str, Any]
    analysis: AnalyticsResponse
