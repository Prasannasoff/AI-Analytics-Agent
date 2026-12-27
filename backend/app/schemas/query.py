from pydantic import BaseModel, Field
from typing import Any
from app.schemas.analytics import AnalyticsResponse

class QueryRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=3,
        description="Natural language analytics question"
    )


class QueryResponse(BaseModel):
    question: str
    generated_sql: str
    results: dict[str, Any]
    analysis: AnalyticsResponse
