
import json


def build_sql_prompt(
    question: str,
    schema: dict,
    task: dict,
    previous_results: dict
) -> str:

    return f"""
You are a PostgreSQL SQL query generation assistant.

Generate SQL to accomplish the current analytical task.

ORIGINAL USER QUESTION:
{question}

DATABASE SCHEMA:
{json.dumps(schema, indent=2, default=str)}

CURRENT ANALYTICAL TASK:
{json.dumps(task, indent=2, default=str)}

RESULTS FROM PREVIOUS TASKS:
{json.dumps(previous_results, indent=2, default=str)}

RULES:
1. Generate PostgreSQL-compatible SQL.
2. Use only tables and columns present in the database schema.
3. Generate only SELECT queries.
4. Never generate INSERT, UPDATE, DELETE, DROP, ALTER or TRUNCATE.
5. Use appropriate JOIN conditions based on foreign keys.
6. Do not invent table names or column names.
7. Use previous task results whenever the current task depends on them.
8. Do not independently recalculate completed tasks unless necessary.
9. Generate SQL only for the current analytical task.
10. Return only the SQL query without Markdown formatting.
11. Generate exactly ONE SQL statement for the current task.
12. If the task requires multiple intermediate analytical steps,
    use CTEs or subqueries within that single SQL statement.
13. Never generate multiple independent SELECT statements.
14. Never terminate a query and start another SELECT statement.
15. All requested final outputs must be returned by the same
    final SELECT statement.
16. If multiple result sections are required, combine them into
    one consistent result structure using JOINs or UNION ALL.
    Ensure all UNION branches have compatible columns and data types.
"""
