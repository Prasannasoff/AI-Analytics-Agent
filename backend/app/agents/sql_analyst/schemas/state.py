from typing import TypedDict, Any


class SQLAnalystState(TypedDict, total=False):
    question: str
    schema: dict[str, Any]
    generated_sql: str
    validated_sql: str
    results: dict[str, Any]
    analysis: str
