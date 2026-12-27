
import json


def build_context_prompt(question: str, conversation_history: list):

    return f"""
You are a conversational context manager for a business analytics agent.

Your responsibility is to understand the user's current question
using the available conversation history.

CURRENT QUESTION:
{question}

CONVERSATION HISTORY:
{json.dumps(conversation_history, default=str)}

INSTRUCTIONS:

1. Determine whether the current question depends on previous conversation context.
2. Resolve references such as "it", "they", "their", "those", "the first one",
   and similar expressions using previous questions and results.
3. Convert follow-up questions into complete, self-contained analytical questions.
4. Preserve the user's original analytical intent.
5. Do not introduce new requirements or assumptions.
6. If the question is independent, keep its original meaning.
7. Use only relevant previous context.
8. Do not generate SQL or an execution plan.
9. If the reference cannot be resolved confidently, do not invent its meaning.
   Keep the question as close to its original meaning as possible and explain
   the ambiguity in relevant_context.

Return the structured context resolution.
"""
