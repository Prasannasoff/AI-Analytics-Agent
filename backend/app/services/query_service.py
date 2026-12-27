from app.agents.sql_analyst.graph import SQLAnalystGraph


class QueryService:

    def __init__(self):
        self.sql_analyst_graph = SQLAnalystGraph()

    def process_query(self, question: str):

        result = self.sql_analyst_graph.run(question)

        return {
            "question": question,
            "generated_sql": result["validated_sql"],
            "results": result["results"],
            "analysis": result["analysis"]
        }