import json

from app.agents.sql_analyst.schemas.state import SQLAnalystState
from app.agents.sql_analyst.prompts.sql_generation import build_sql_prompt
from app.llm.provider import LLMProvider

llm_provider = LLMProvider()


def generate_sql(state: SQLAnalystState):
    prompt = build_sql_prompt(
        question=state["question"],
        schema=json.dumps(state["schema"], indent=2)
    )

    generated_sql = llm_provider.generate(prompt)

    return {"generated_sql": generated_sql}
