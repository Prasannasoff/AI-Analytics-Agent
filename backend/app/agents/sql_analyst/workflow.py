
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver

from app.agents.sql_analyst.schemas.state import SQLAnalystState

from app.agents.sql_analyst.nodes.manage_context import manage_context
from app.agents.sql_analyst.nodes.plan_analytics import plan_analytics

from app.agents.sql_analyst.services.task_executor import TaskExecutor
from app.agents.sql_analyst.services.memory_retriever import build_turn_memory
from app.core.config import settings
from app.repositories.database_schema_repository import SchemaRepository


schema_repository = SchemaRepository()
task_executor = TaskExecutor()


def prepare_request(state: SQLAnalystState):
    return {
        "resolved_question": "",
        "is_follow_up": False,
        "relevant_context": "",
        "relevant_turn_indices": [],
        "retrieved_memory": [],
        "execution_plan": [],
        "completed_tasks": [],
        "current_task": {},
        "task_results": {},
        "generated_sql": "",
        "validated_sql": "",
        "results": {},
        "analysis": {}
    }


def load_schema(state: SQLAnalystState):
    schema = schema_repository.get_database_schema()
    return {"schema": schema}


def execute_tasks(state: SQLAnalystState):

    execution_result = task_executor.execute(
        question=state["resolved_question"],
        schema=state["schema"],
        execution_plan=state["execution_plan"]
    )

    completed_tasks = execution_result["completed_tasks"]
    
    results = {
        "tasks": [
            {
                "task_id": task["task_id"],
                "description": task["description"],
                "generated_sql": task["generated_sql"],
                "validated_sql": task["validated_sql"],
                "results": task["results"],
                "status": task["status"]
            }
            for task in completed_tasks
        ]
    }

    analysis = {
        "datasets": [
            {
                "id": task["task_id"],
                "description": task["description"],
                "columns": task["results"]["columns"],
                "rows": task["results"]["rows"]
            }
            for task in completed_tasks
        ]
    }

    return {
        "completed_tasks": completed_tasks,
        "task_results": execution_result["task_results"],
        "generated_sql": (
            completed_tasks[0]["generated_sql"]
            if len(completed_tasks) == 1 else ""
        ),
        "results": results,
        "analysis": analysis
    }


def save_conversation(state: SQLAnalystState):
    history = state.get("conversation_history", [])
    next_turn_index = (history[-1]["turn_index"] + 1) if history else 1

    turn_memory = build_turn_memory(
        turn_index=next_turn_index,
        question=state["question"],
        resolved_question=state["resolved_question"],
        execution_plan=state["execution_plan"],
        completed_tasks=state["completed_tasks"],
        max_rows=settings.MEMORY_MAX_STORED_ROWS,
    )

    return {
        "conversation_history": [turn_memory]
    }


def build_workflow(checkpointer=None):

    workflow = StateGraph(SQLAnalystState)

    workflow.add_node("prepare_request", prepare_request)
    workflow.add_node("load_schema", load_schema)
    workflow.add_node("manage_context", manage_context)
    workflow.add_node("plan_analytics", plan_analytics)
    workflow.add_node("execute_tasks", execute_tasks)
    # workflow.add_node("analyze_results", analyze_results)
    workflow.add_node("save_conversation", save_conversation)

    workflow.add_edge(START, "prepare_request")
    workflow.add_edge("prepare_request", "load_schema")
    workflow.add_edge("load_schema", "manage_context")
    workflow.add_edge("manage_context", "plan_analytics")
    workflow.add_edge("plan_analytics", "execute_tasks")
    workflow.add_edge("execute_tasks", "save_conversation")
    workflow.add_edge("save_conversation", END)

    if checkpointer is None:
        checkpointer = InMemorySaver()

    return workflow.compile(checkpointer=checkpointer)
