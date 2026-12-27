
from app.llm.provider import LLMProvider
from app.agents.sql_analyst.schemas.context import ContextResolution
from app.agents.sql_analyst.prompts.context_management import build_context_prompt


llm_provider = LLMProvider()


def manage_context(state):

    question = state["question"]
    conversation_history = state.get("conversation_history", [])

    # No previous conversation: use the original question.
    if not conversation_history:
        return {
            "resolved_question": question,
            "is_follow_up": False,
            "relevant_context": ""
        }

    prompt = build_context_prompt(
        question=question,
        conversation_history=conversation_history
    )

    resolution = llm_provider.generate_structured(
        prompt=prompt,
        response_schema=ContextResolution,
        schema_name="context_resolution"
    )

    return {
        "resolved_question": resolution.resolved_question,
        "is_follow_up": resolution.is_follow_up,
        "relevant_context": resolution.relevant_context
    }
