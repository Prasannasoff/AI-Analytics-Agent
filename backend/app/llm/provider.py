import logging

from groq import Groq
from langsmith import traceable

from app.core.config import settings
from pydantic import BaseModel

logger = logging.getLogger(__name__)


class LLMProvider:

    def __init__(self):
        self.client = Groq(api_key=settings.GROQ_API_KEY)
        self.model = settings.GROQ_MODEL

    def _log_cache_usage(self, call_name: str, usage) -> None:
        if usage is None:
            logger.info("%s: no usage returned by Groq", call_name)
            return

        cached_tokens = (
            usage.prompt_tokens_details.cached_tokens
            if usage.prompt_tokens_details is not None
            else None
        )
        logger.info(
            "%s: prompt_tokens=%s cached_tokens=%s total_tokens=%s "
            "cache_hit=%s",
            call_name,
            usage.prompt_tokens,
            cached_tokens,
            usage.total_tokens,
            bool(cached_tokens),
        )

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

        self._log_cache_usage("generate", response.usage)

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

        self._log_cache_usage("generate_structured", response.usage)

        content = response.choices[0].message.content

        return response_schema.model_validate_json(content)