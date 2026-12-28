from typing import Any

# Stores the current conversation turn as structured memory.

# After a request is completed, this function collects the user's question,
# resolved question, database tables used, and SQL execution results.

# Each turn is stored with a unique sequential turn_index so that previous
# results can be identified and retrieved during follow-up questions.
def build_turn_memory(
    turn_index: int,
    question: str,
    resolved_question: str,
    execution_plan: list[dict[str, Any]],
    completed_tasks: list[dict[str, Any]],
    max_rows: int | None = None,
) -> dict[str, Any]:
    """Build a compact, task-ID-free structured memory record for a completed turn."""
    tables_used: list[str] = []
    seen_tables: set[str] = set()
    for task in execution_plan:
        for table in task.get("required_tables", []):
            if table not in seen_tables:
                seen_tables.add(table)
                tables_used.append(table)

    datasets: list[dict[str, Any]] = []
    for task in completed_tasks:
        results = task.get("results", {})
        all_rows = results.get("rows", [])
        stored_rows = all_rows[:max_rows] if max_rows is not None else list(all_rows)
        datasets.append({
            "description": task.get("description", ""),
            "columns": results.get("columns", []),
            "row_count": len(all_rows),
            "rows": stored_rows,
            "truncated": max_rows is not None and len(all_rows) > max_rows,
        })

    return {
        "turn_index": turn_index,
        "question": question,
        "resolved_question": resolved_question,
        "tables_used": tables_used,
        "datasets": datasets,
    }

# Creates a lightweight index of previous conversation turns.

# The full conversation history contains actual SQL result rows, which can
# be large. Instead of sending all those rows to the Context Manager, this
# function creates a metadata-only summary of each turn.

# The summary includes the turn index, questions, tables used, dataset
# descriptions, column names, and row counts.

# The Context Manager uses this index to identify which previous turns
# are relevant to the current follow-up question.
def build_turn_index(
    conversation_history: list[dict[str, Any]],
    index_window: int | None = None,
) -> list[dict[str, Any]]:
    """Build a metadata-only index of stored turns for Context Manager selection."""
    if not conversation_history:
        return []

    window = conversation_history[-index_window:] if index_window is not None else conversation_history

    return [
        {
            "turn_index": turn.get("turn_index"),
            "question": turn.get("question", ""),
            "resolved_question": turn.get("resolved_question", ""),
            "tables_used": turn.get("tables_used", []),
            "datasets": [
                {
                    "description": ds.get("description", ""),
                    "columns": ds.get("columns", []),
                    "row_count": ds.get("row_count", 0),
                }
                for ds in turn.get("datasets", [])
            ],
        }
        for turn in window
    ]

# Retrieves complete previous conversation results selected by the Context Manager.

# The Context Manager identifies relevant turns using the lightweight
# Turn Index and returns their turn_index values.

# This function uses those indices to retrieve the corresponding complete
# Turn Memory records, including their actual SQL result rows.

# The retrieved records are passed to the Analytics Planner so it can
# understand previous entities, IDs, and values when generating new SQL tasks.

# If the current question is independent, no previous memory is retrieved.
def retrieve_turns_by_indices(
    conversation_history: list[dict[str, Any]],
    relevant_turn_indices: list[int],
    is_follow_up: bool,
) -> list[dict[str, Any]]:
    """Retrieve complete stored turn records for the indices selected by Context Manager."""
    if not is_follow_up or not conversation_history:
        return []

    target_indices = set(relevant_turn_indices)
    matched = [
        turn for turn in conversation_history
        if turn.get("turn_index") in target_indices
    ]

    return matched
