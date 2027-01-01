from app.agents.sql_analyst.agent import SQLAnalystAgent


class QueryService:

    def __init__(self):
        self.sql_analyst_graph = SQLAnalystAgent()

    def process_query(self, question: str, thread_id: str):

        result = self.sql_analyst_graph.run(question, thread_id)

        return {
            "question": question,
            "thread_id": thread_id,
            "generated_sql": result["generated_sql"],
            "visualizations": result["visualizations"]
        }
