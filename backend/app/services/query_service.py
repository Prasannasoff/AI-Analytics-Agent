import json

from app.llm.provider import LLMProvider
from app.services.schema_service import SchemaService
from app.agents.sql_analyst.prompts import build_sql_prompt
from app.agents.sql_analyst.validator import SQLValidator
from app.agents.sql_analyst.executor import SQLExecutor


class QueryService:

    def __init__(self):
        self.llm_provider = LLMProvider()
        self.schema_service = SchemaService()
        self.sql_validator = SQLValidator()
        self.sql_executor = SQLExecutor()

    def process_query(self, question: str):

        schema = self.schema_service.get_database_schema()

        prompt = build_sql_prompt(
            question=question,
            schema=json.dumps(schema, indent=2)
        )

        generated_sql = self.llm_provider.generate(prompt)

        validated_sql = self.sql_validator.validate(generated_sql)

        results = self.sql_executor.execute(validated_sql)

        return {
            "question": question,
            "generated_sql": validated_sql,
            "results": results
        }