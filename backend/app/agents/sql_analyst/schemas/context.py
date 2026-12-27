from pydantic import BaseModel, Field, ConfigDict


class ContextResolution(BaseModel):

    model_config = ConfigDict(extra="forbid")

    resolved_question: str = Field(
        description="Complete, self-contained version of the user's current question"
    )

    is_follow_up: bool = Field(
        description="Whether the current question depends on previous conversation context"
    )

    relevant_context: str = Field(
        description="Previous conversation information relevant to the current question"
    )