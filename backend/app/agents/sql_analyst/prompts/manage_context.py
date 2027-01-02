import json


def build_context_prompt(question: str, turn_index: list):

    return f"""
You are a conversational context manager for a business analytics agent.

Your responsibility is to understand the user's current question
and select which previous conversation turns (if any) are needed to answer it.

INSTRUCTIONS:

1. Determine whether the current question depends on previous conversation context (`is_follow_up`).
2. Select `relevant_turn_indices`: list the exact `turn_index` values whose stored datasets
   are needed to resolve references (such as "it", "they", "their", "those", "them",
   "these 5", "the first two") or carry over filters/entities.
   Return an empty list if `is_follow_up` is false.
3. Convert follow-up questions into complete, self-contained analytical questions in
   `resolved_question`, making clear what previous result set or entity group is referenced.
4. Summarize any relevant filters, metrics, or scope in `relevant_context`.
5. Preserve the user's original analytical intent. Do not introduce new requirements or assumptions.
6. If the question is independent, keep its original meaning and set `is_follow_up` to false.
7. Do not generate SQL or an execution plan.
8. If a reference cannot be resolved confidently, do not invent its meaning.
   Keep the question as close to its original meaning as possible and explain
   the ambiguity in `relevant_context`.

Return the structured context resolution.

CURRENT QUESTION:
{question}

CONVERSATION TURN INDEX:
{json.dumps(turn_index, default=str)}
"""
