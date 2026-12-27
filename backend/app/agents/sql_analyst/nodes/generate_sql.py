
from app.agents.sql_analyst.schemas.state import SQLAnalystState
from app.agents.sql_analyst.prompts.sql_generation import build_sql_prompt
from app.llm.provider import LLMProvider

llm_provider = LLMProvider()


def generate_sql(state: SQLAnalystState):

    prompt = build_sql_prompt(
        question=state["question"],
        schema=state["schema"],
        task=state["current_task"],
        previous_results=state.get("task_results", {})
    )

    generated_sql = llm_provider.generate(prompt)

    return {"generated_sql": generated_sql}
