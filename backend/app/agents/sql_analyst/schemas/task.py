from pydantic import BaseModel, Field, ConfigDict


class AnalyticsTask(BaseModel):

    model_config = ConfigDict(extra="forbid")

    task_id: str = Field(
        description="Unique identifier for the task"
    )

    description: str = Field(
        description="Analytical objective of this task"
    )
    
    required_tables: list[str] = Field(
        description="Exact database table names required to execute this task"
    )

    depends_on: list[str] = Field(
        description="IDs of tasks that must complete before this task. "
                    "Return an empty list if there are no dependencies."
    )

    expected_output: str = Field(
        description="Expected result from executing this task"
    )


class AnalyticsPlan(BaseModel):

    model_config = ConfigDict(extra="forbid")

    tasks: list[AnalyticsTask] = Field(
        description="Ordered analytical tasks required to answer the question"
    )