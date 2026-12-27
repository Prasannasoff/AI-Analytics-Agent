
from app.agents.sql_analyst.workers.sql_worker.worker import SQLWorker


class TaskExecutor:

    def __init__(self):
        self.sql_worker = SQLWorker()

    def execute(
        self,
        question: str,
        schema: dict,
        execution_plan: list[dict],
    ):

        pending_tasks = {
            task["task_id"]: task
            for task in execution_plan
        }

        completed_tasks = []
        task_results = {}

        # Validate task IDs
        if len(pending_tasks) != len(execution_plan):
            raise ValueError("Duplicate task IDs found in execution plan")

        # Validate dependencies
        task_ids = set(pending_tasks)

        for task in execution_plan:
            dependencies = set(task.get("depends_on", []))

            if not dependencies.issubset(task_ids):
                raise ValueError(
                    f"Invalid dependencies in task {task['task_id']}"
                )

            if task["task_id"] in dependencies:
                raise ValueError(
                    f"Task {task['task_id']} cannot depend on itself"
                )

        while pending_tasks:

            ready_tasks = [
                task
                for task in pending_tasks.values()
                if all(
                    dependency in task_results
                    for dependency in task.get("depends_on", [])
                )
            ]

            if not ready_tasks:
                raise ValueError(
                    "Unable to execute remaining tasks. "
                    "Circular or unresolved dependencies detected."
                )

            # Sequential execution for now
            task = ready_tasks[0]

            result = self.sql_worker.execute(
                question=question,
                schema=schema,
                task=task,
                previous_results={
                    dependency: task_results[dependency]
                    for dependency in task.get("depends_on", [])
                }
            )

            task_results[task["task_id"]] = result

            completed_tasks.append(result)

            del pending_tasks[task["task_id"]]

        print("TASK EXECUTOR OUTPUT:", completed_tasks)

        return {
            "completed_tasks": completed_tasks,
            "task_results": task_results
        }
