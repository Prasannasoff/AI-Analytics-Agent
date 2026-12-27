from groq import Groq
from langsmith import traceable

from app.core.config import settings
from pydantic import BaseModel


class LLMProvider:

    def __init__(self):
        self.client = Groq(api_key=settings.GROQ_API_KEY)
        self.model = settings.GROQ_MODEL

    @traceable(name="groq_generate", run_type="llm")
    def generate(self, prompt: str) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0
        )

        return response.choices[0].message.content.strip()

    @traceable(name="groq_generate_structured", run_type="llm")
    def generate_structured(
        self,
        prompt: str,
        response_schema: type[BaseModel],
        schema_name: str = "analytics_response"
    ):
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0,
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": schema_name,
                    "strict": True,
                    "schema": response_schema.model_json_schema()
                }
            }
        )

        content = response.choices[0].message.content

        return response_schema.model_validate_json(content)