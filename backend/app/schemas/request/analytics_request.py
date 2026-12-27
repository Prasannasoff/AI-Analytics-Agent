from pydantic import BaseModel, Field
from uuid import UUID


class QueryRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=3,
        description="Natural language analytics question"
    )
    thread_id: UUID = Field(
        ...,
        description="Unique conversation identifier"
    )
