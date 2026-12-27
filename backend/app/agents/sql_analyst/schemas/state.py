
from typing import TypedDict, Any, Annotated
import operator



class SQLAnalystState(TypedDict, total=False):

    # Current request
    question: str
    resolved_question: str
    is_follow_up: bool
    relevant_context: str
    # Database schema
    schema: dict[str, Any]

    # Conversation context
    conversation_history: Annotated[
        list[dict[str, Any]],
        operator.add
    ]

    # Analytics planning
    execution_plan: list[dict[str, Any]]
    current_task: dict[str, Any]

    # Task execution
    completed_tasks: list[dict[str, Any]]
    task_results: dict[str, Any]

    # SQL execution details
    generated_sql: str
    validated_sql: str
    results: dict[str, Any]

    # Final response
    analysis: dict[str, Any]
