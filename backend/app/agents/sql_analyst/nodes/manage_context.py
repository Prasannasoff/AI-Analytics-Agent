from app.llm.provider import LLMProvider
from app.core.config import settings
from app.agents.sql_analyst.schemas.context import ContextResolution
from app.agents.sql_analyst.prompts.context_management import build_context_prompt
from app.agents.sql_analyst.services.memory_retriever import (
    build_turn_index,
    retrieve_turns_by_indices,
)


llm_provider = LLMProvider()


def manage_context(state):

    question = state["question"]
    conversation_history = state.get("conversation_history", [])

    # No previous conversation: use the original question.
    if not conversation_history:
        return {
            "resolved_question": question,
            "is_follow_up": False,
            "relevant_context": "",
            "relevant_turn_indices": [],
            "retrieved_memory": [],
        }

    turn_index = build_turn_index(
        conversation_history=conversation_history,
        index_window=settings.MEMORY_INDEX_WINDOW_TURNS,
    )

    prompt = build_context_prompt(
        question=question,
        turn_index=turn_index,
    )

    resolution = llm_provider.generate_structured(
        prompt=prompt,
        response_schema=ContextResolution,
        schema_name="context_resolution"
    )

    retrieved_memory = retrieve_turns_by_indices(
        conversation_history=conversation_history,
        relevant_turn_indices=resolution.relevant_turn_indices,
        is_follow_up=resolution.is_follow_up,
    )

    return {
        "resolved_question": resolution.resolved_question,
        "is_follow_up": resolution.is_follow_up,
        "relevant_context": resolution.relevant_context,
        "relevant_turn_indices": resolution.relevant_turn_indices,
        "retrieved_memory": retrieved_memory,
    }
