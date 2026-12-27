from app.agents.sql_analyst.schemas.state import SQLAnalystState
from app.agents.sql_analyst.services.sql_validator import SQLValidator

sql_validator = SQLValidator()


def validate_sql(state: SQLAnalystState):
    validated_sql = sql_validator.validate(
        state["generated_sql"]
    )

    return {"validated_sql": validated_sql}
