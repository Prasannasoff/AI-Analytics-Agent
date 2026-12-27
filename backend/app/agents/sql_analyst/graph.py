import json

from langgraph.graph import StateGraph, START, END

from app.agents.sql_analyst.state import SQLAnalystState
from app.agents.sql_analyst.prompts import (
    build_sql_prompt,
    build_analytics_prompt
)
from app.agents.sql_analyst.validator import SQLValidator
from app.agents.sql_analyst.executor import SQLExecutor
from app.agents.sql_analyst.analytics import AnalyticsAgent
from app.llm.provider import LLMProvider
from app.services.schema_service import SchemaService
from app.schemas.analytics import AnalyticsResponse


class SQLAnalystGraph:

    def __init__(self):
        self.llm_provider = LLMProvider()
        self.schema_service = SchemaService()
        self.sql_validator = SQLValidator()
        self.sql_executor = SQLExecutor()
        self.analytics_agent = AnalyticsAgent()

        self.graph = self.build_graph()

    def load_schema(self, state: SQLAnalystState):
        schema = self.schema_service.get_database_schema()
        return {"schema": schema}

    def generate_sql(self, state: SQLAnalystState):
        prompt = build_sql_prompt(
            question=state["question"],
            schema=json.dumps(state["schema"], indent=2)
        )

        generated_sql = self.llm_provider.generate(prompt)

        return {"generated_sql": generated_sql}

    def validate_sql(self, state: SQLAnalystState):
        validated_sql = self.sql_validator.validate(
            state["generated_sql"]
        )

        return {"validated_sql": validated_sql}

    def execute_sql(self, state: SQLAnalystState):
        results = self.sql_executor.execute(
            state["validated_sql"]
        )

        return {"results": results}

    def analyze_results(self, state: SQLAnalystState):

        prompt = build_analytics_prompt(
            question=state["question"],
            results=state["results"]
        )

        analysis = self.llm_provider.generate_structured(
            prompt=prompt,
            response_schema=AnalyticsResponse
        )

        return {"analysis": analysis.model_dump()}

    def build_graph(self):

        workflow = StateGraph(SQLAnalystState)

        workflow.add_node("load_schema", self.load_schema)
        workflow.add_node("generate_sql", self.generate_sql)
        workflow.add_node("validate_sql", self.validate_sql)
        workflow.add_node("execute_sql", self.execute_sql)
        workflow.add_node("analyze_results", self.analyze_results)

        workflow.add_edge(START, "load_schema")
        workflow.add_edge("load_schema", "generate_sql")
        workflow.add_edge("generate_sql", "validate_sql")
        workflow.add_edge("validate_sql", "execute_sql")
        workflow.add_edge("execute_sql", "analyze_results")
        workflow.add_edge("analyze_results", END)

        return workflow.compile()

    def run(self, question: str):
        return self.graph.invoke({
            "question": question
        })