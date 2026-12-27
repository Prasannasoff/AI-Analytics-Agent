from app.agents.sql_analyst.workflow import build_workflow


class SQLAnalystAgent:

    def __init__(self):
        self.graph = build_workflow()

    def run(self, question: str):
        return self.graph.invoke({
            "question": question
        })
