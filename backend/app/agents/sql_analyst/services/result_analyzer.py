from collections import Counter

from app.llm.provider import LLMProvider
from app.agents.sql_analyst.schemas.analysis_output import AnalyticsLLMResponse
from app.agents.sql_analyst.prompts.result_analysis import build_analytics_prompt


class AnalyticsAgent:

    def __init__(self):
        self.llm_provider = LLMProvider()

    def build_analytics_context(self, results: dict) -> dict:

        rows = results["rows"]
        context = {
            "columns": results["columns"],
            "row_count": results["row_count"],
            "sample_rows": rows[:3],
            "column_summaries": {}
        }

        for column in results["columns"]:

            values = [
                row[column]
                for row in rows
                if row.get(column) is not None
            ]

            summary = {
                "non_null_count": len(values),
                "distinct_count": len(set(values))
            }

            numeric_values = [
                value for value in values
                if isinstance(value, (int, float))
                and not isinstance(value, bool)
            ]

            if numeric_values:
                summary["min"] = min(numeric_values)
                summary["max"] = max(numeric_values)
                summary["average"] = round(
                    sum(numeric_values) / len(numeric_values), 2
                )

            value_counts = Counter(values)

            summary["top_values"] = [
                {
                    "value": value,
                    "count": count
                }
                for value, count in value_counts.most_common(5)
            ]

            context["column_summaries"][column] = summary

        return context

    def analyze(self, question: str, results: dict) -> dict:

        analytics_context = self.build_analytics_context(results)

        prompt = build_analytics_prompt(
            question=question,
            results=analytics_context
        )

        analysis = self.llm_provider.generate_structured(
            prompt=prompt,
            response_schema=AnalyticsLLMResponse
        )
        response = {
            "answer": analysis.answer,
            "response_type": analysis.response_type
        }

        if analysis.response_type in ["list", "table", "comparison"]:
            response["data"] = results["rows"]

        return response
