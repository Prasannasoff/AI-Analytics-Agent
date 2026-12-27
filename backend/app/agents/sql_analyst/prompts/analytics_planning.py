
def build_analytics_planning_prompt(
    question: str,
    schema: dict,
    conversation_context: str,
    conversation_history: list,
    previous_results: dict
):

    return f"""
You are an analytics planning orchestrator.

Your responsibility is to convert the user's analytical question
into a sequence of well-defined analytical tasks.

USER QUESTION:
{question}

DATABASE SCHEMA:
{schema}

RELEVANT CONVERSATION CONTEXT:
{conversation_context}

CONVERSATION HISTORY:
{conversation_history}

PREVIOUS RESULTS:
{previous_results}

INSTRUCTIONS:

1. Understand the complete analytical objective.
2. Break complex questions into smaller, independently executable tasks.
3. Each task must represent one clear analytical objective.
4. Identify dependencies between tasks using task IDs.
5. A task must depend on another task only when it requires that task's results.
6. Independent tasks should have no unnecessary dependencies.
7. Each task must have a clear expected output.
8. Use the database schema to ensure tasks are relevant to available data.
9. Reuse previous results when the current question refers to previously identified entities.
10. Do not create unnecessary tasks for simple questions.
11. Do not generate SQL.
12. Every task must be executable through a read-only SQL query.
13. Ensure all task dependencies reference existing task IDs.
14. Avoid circular dependencies.

Return a structured analytics plan.
"""
