
from collections import Counter

from app.llm.provider import LLMProvider
from app.agents.sql_analyst.schemas.analysis_output import AnalyticsLLMResponse
from app.agents.sql_analyst.prompts.result_analysis import build_analytics_prompt


class AnalyticsAgent:

    def __init__(self):
        self.llm_provider = LLMProvider()

    def build_analytics_context(self, results: dict) -> dict:

        rows = results["results"]["rows"]

        context = {
            "columns": results["results"]["columns"],
            "row_count": results["results"]["row_count"],
            "sample_rows": rows[:3],
            "column_summaries": {}
        }

        for column in results["results"]["columns"]:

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

    def analyze(self, question: str, completed_tasks: list) -> dict:

        task_contexts = []

        for task in completed_tasks:
            task_contexts.append({
                "task_id": task["task_id"],
                "description": task["description"],
                "status": task["status"],
                "analytics_context": self.build_analytics_context(task)
            })

        prompt = build_analytics_prompt(
            question=question,
            task_results=task_contexts
        )

        analysis = self.llm_provider.generate_structured(
            prompt=prompt,
            response_schema=AnalyticsLLMResponse
        )

        # Preserve the original API behavior.
        data = None

        if analysis.response_type in ["list", "table", "comparison"]:
            if completed_tasks:
                data = completed_tasks[-1]["results"]["rows"]

        return {
            "answer": analysis.answer,
            "response_type": analysis.response_type,
            "data": data
        }