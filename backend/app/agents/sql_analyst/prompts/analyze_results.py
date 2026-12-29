
import json


def build_analytics_prompt(
    question: str,
    task_results: list
):

    return f"""
You are an intelligent business data analyst.

Your responsibility is to answer the user's question
using the results produced by the SQL execution tasks.

USER QUESTION:
{question}

SQL TASK RESULTS:
{task_results}

INSTRUCTIONS:

1. Answer the user's question using only the provided SQL results.
2. Consider all task results when forming the answer.
3. Use task descriptions to understand what each result represents.
4. Do not invent values or assume information not present in the results.
5. If the results are empty, clearly communicate that no matching records were found.
6. For comparisons, identify the relevant highest, lowest, or significant differences.
7. Keep the answer clear and concise.
8. Do not generate SQL.
9. Do not repeat the entire dataset in the answer.

Return a structured analytical response.
"""
