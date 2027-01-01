
from typing import TypedDict, Any, Annotated

from app.core.config import settings


def append_turn_memory(
    existing: list[dict[str, Any]] | None,
    new_items: list[dict[str, Any]] | None,
) -> list[dict[str, Any]]:
    """Append new turn memories while keeping history bounded to MEMORY_MAX_HISTORY_TURNS."""
    combined = list(existing or []) + list(new_items or [])
    max_turns = settings.MEMORY_MAX_HISTORY_TURNS
    return combined[-max_turns:] if max_turns is not None else combined


class SQLAnalystState(TypedDict, total=False):

    # Current request
    question: str
    resolved_question: str
    is_follow_up: bool
    relevant_context: str
    relevant_turn_indices: list[int]
    retrieved_memory: list[dict[str, Any]]

    # Database schema
    schema: dict[str, Any]

    # Conversation context
    conversation_history: Annotated[
        list[dict[str, Any]],
        append_turn_memory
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
    visualizations: list[dict[str, Any]]
