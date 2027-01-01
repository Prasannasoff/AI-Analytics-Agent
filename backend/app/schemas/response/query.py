from pydantic import BaseModel

from app.agents.sql_analyst.schemas.visualization import Visualization


class QueryResponse(BaseModel):
    question: str
    thread_id: str
    generated_sql: str
    visualizations: list[Visualization]
