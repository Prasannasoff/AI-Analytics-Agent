
from app.agents.sql_analyst.nodes.generate_sql import generate_sql
from app.agents.sql_analyst.nodes.validate_sql import validate_sql
from app.agents.sql_analyst.nodes.execute_sql import execute_sql


class SQLWorker:

    def execute(
        self,
        question: str,
        schema: dict,
        task: dict,
        previous_results: dict
    ):

        state = {
            "question": question,
            "schema": schema,
            "current_task": task,
            "task_results": previous_results
        }

        # Generate SQL for the current task
        state.update(generate_sql(state))

        # Validate generated SQL
        state.update(validate_sql(state))

        # Execute validated SQL
        state.update(execute_sql(state))
        print("SQL WORKER OUTPUT:", result if False else {
    "keys": list(state.keys()),
    "results_keys": list(state["results"].keys())
})

        return {
            "task_id": task["task_id"],
            "description": task["description"],
            "generated_sql": state["generated_sql"],
            "validated_sql": state["validated_sql"],
            "results": state["results"],
            "status": "completed"
        }
