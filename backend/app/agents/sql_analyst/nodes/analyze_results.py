from app.agents.sql_analyst.schemas.state import SQLAnalystState
from app.agents.sql_analyst.services.result_analyzer import AnalyticsAgent

analytics_agent = AnalyticsAgent()


def analyze_results(state: SQLAnalystState):

    analysis = analytics_agent.analyze(
        question=state["resolved_question"],
        completed_tasks=state["completed_tasks"]
    )

    return {
        "analysis": analysis
    }