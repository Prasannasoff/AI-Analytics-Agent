from typing import Any
from pydantic import BaseModel


class AnalyticsDataset(BaseModel):
    id: str
    description: str
    columns: list[str]
    rows: list[dict[str, Any]]


class AnalyticsResponse(BaseModel):
    datasets: list[AnalyticsDataset]


class QueryResponse(BaseModel):
    question: str
    thread_id: str
    generated_sql: str
    results: dict[str, Any]
    analysis: AnalyticsResponse