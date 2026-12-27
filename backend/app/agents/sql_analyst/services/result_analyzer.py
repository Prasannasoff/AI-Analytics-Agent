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

            values = []
            numeric_values = []
            value_counts = Counter()

            for row in rows:
                value = row.get(column)

                if value is None:
                    continue

                values.append(value)
                value_counts[value] += 1

                if isinstance(value, (int, float)) and not isinstance(value, bool):
                    numeric_values.append(value)

            summary = {
                "non_null_count": len(values),
                "distinct_count": len(value_counts),
                "top_values": [
                    {
                        "value": value,
                        "count": count
                    }
                    for value, count in value_counts.most_common(5)
                ]
            }

            if numeric_values:
                summary["min"] = min(numeric_values)
                summary["max"] = max(numeric_values)
                summary["average"] = round(
                    sum(numeric_values) / len(numeric_values), 2
                )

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
