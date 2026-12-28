from langsmith import traceable

from app.agents.sql_analyst.workflow import build_workflow


class SQLAnalystAgent:

    def __init__(self, checkpointer=None):
        self.graph = build_workflow(checkpointer=checkpointer)

    @traceable(name="sql_analyst_agent", run_type="chain")
    def run(self, question: str, thread_id: str):
        config = {
            "configurable": {
                "thread_id": thread_id
            }
        }
        result= self.graph.invoke(
            {"question": question},
            config=config
        )
        print("AGENT RESULTS TYPE:", type(result.get("results")))
        print("AGENT RESULTS:", result.get("results"))
        return result
