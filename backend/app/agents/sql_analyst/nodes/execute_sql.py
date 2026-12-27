from app.agents.sql_analyst.schemas.state import SQLAnalystState
from app.agents.sql_analyst.services.sql_executor import SQLExecutor

sql_executor = SQLExecutor()


def execute_sql(state: SQLAnalystState):
    results = sql_executor.execute(
        state["validated_sql"]
    )

    return {"results": results}
