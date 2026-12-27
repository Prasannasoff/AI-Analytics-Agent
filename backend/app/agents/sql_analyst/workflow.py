from langgraph.graph import StateGraph, START, END

from app.agents.sql_analyst.schemas.state import SQLAnalystState
from app.agents.sql_analyst.nodes.generate_sql import generate_sql
from app.agents.sql_analyst.nodes.validate_sql import validate_sql
from app.agents.sql_analyst.nodes.execute_sql import execute_sql
from app.agents.sql_analyst.nodes.analyze_results import analyze_results
from app.repositories.database_schema_repository import SchemaRepository

schema_repository = SchemaRepository()


def load_schema(state: SQLAnalystState):
    schema = schema_repository.get_database_schema()
    return {"schema": schema}


def build_workflow():

    workflow = StateGraph(SQLAnalystState)

    workflow.add_node("load_schema", load_schema)
    workflow.add_node("generate_sql", generate_sql)
    workflow.add_node("validate_sql", validate_sql)
    workflow.add_node("execute_sql", execute_sql)
    workflow.add_node("analyze_results", analyze_results)

    workflow.add_edge(START, "load_schema")
    workflow.add_edge("load_schema", "generate_sql")
    workflow.add_edge("generate_sql", "validate_sql")
    workflow.add_edge("validate_sql", "execute_sql")
    workflow.add_edge("execute_sql", "analyze_results")
    workflow.add_edge("analyze_results", END)

    return workflow.compile()
