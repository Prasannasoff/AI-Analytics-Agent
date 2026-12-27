
from app.llm.provider import LLMProvider

from app.agents.sql_analyst.schemas.task import AnalyticsPlan
from app.agents.sql_analyst.prompts.analytics_planning import (
    build_analytics_planning_prompt
)


llm_provider = LLMProvider()


def plan_analytics(state):

    prompt = build_analytics_planning_prompt(
        question=state["resolved_question"],
        schema=state["schema"],
        conversation_context=state.get("relevant_context", ""),
        conversation_history=state.get("conversation_history", []),
        previous_results=state.get("task_results", {})
    )

    plan = llm_provider.generate_structured(
        prompt=prompt,
        response_schema=AnalyticsPlan,
        schema_name="analytics_plan"
    )

    return {
        "execution_plan": [
            task.model_dump()
            for task in plan.tasks
        ]
    }
