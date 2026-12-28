from pydantic import BaseModel, Field, ConfigDict


class ContextResolution(BaseModel):

    model_config = ConfigDict(extra="forbid")

    resolved_question: str = Field(
        description="Complete, self-contained version of the user's current question"
    )

    is_follow_up: bool = Field(
        description="Whether the current question depends on previous conversation context"
    )

    relevant_turn_indices: list[int] = Field(
        description="List of turn_index values from the conversation turn index needed to answer this question; empty if not a follow-up"
    )

    relevant_context: str = Field(
        description="Concise summary of relevant previous conversation filters, metrics, and context"
    )
