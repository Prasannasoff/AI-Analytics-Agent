from datetime import datetime
from typing import Any

from app.agents.sql_analyst.schemas.visualization import (
    ChartSeries,
    ChartVisualization,
    ListVisualization,
    TableVisualization,
    TextVisualization,
    Visualization,
)

_DATE_NAME_HINTS = ("date", "month", "year", "day", "time", "period", "quarter")
_PIE_ELIGIBLE_ROW_LIMIT = 7


def _humanize(column: str) -> str:
    return column.replace("_", " ").strip().title()


def _is_numeric(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _is_identifier_column(column: str) -> bool:
    name = column.lower()
    return name == "id" or name.endswith("_id")


def _looks_like_date_value(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
        return True
    except ValueError:
        return False


def _is_date_column(column: str, values: list[Any]) -> bool:
    if any(hint in column.lower() for hint in _DATE_NAME_HINTS):
        return True

    non_null = [value for value in values if value is not None]
    if not non_null:
        return False

    return all(_looks_like_date_value(value) for value in non_null)


def _classify_column(column: str, values: list[Any]) -> str:
    """Classify a column as a chartable 'measure' (numeric, non-identifier) or a 'dimension'."""
    if _is_identifier_column(column):
        return "dimension"

    non_null = [value for value in values if value is not None]
    if non_null and all(_is_numeric(value) for value in non_null):
        return "measure"

    return "dimension"


def build_visualization(task: dict[str, Any]) -> Visualization:
    """Deterministically choose a chart-ready presentation for one completed task's SQL result."""

    task_id = task["task_id"]
    title = task.get("description", "")
    results = task["results"]
    columns: list[str] = results["columns"]
    rows: list[dict[str, Any]] = results["rows"]
    row_count = results.get("row_count", len(rows))

    if row_count == 0:
        return TextVisualization(id=task_id, title=title, answer="No matching records found.")

    if len(columns) == 1:
        column = columns[0]

        if row_count == 1:
            return TextVisualization(
                id=task_id,
                title=title,
                answer=f"{_humanize(column)}: {rows[0].get(column)}",
            )

        return ListVisualization(
            id=task_id,
            title=title,
            items=[row.get(column) for row in rows],
        )

    dimensions: list[str] = []
    measures: list[str] = []

    for column in columns:
        values = [row.get(column) for row in rows]
        role = _classify_column(column, values)
        (dimensions if role == "dimension" else measures).append(column)

    if len(dimensions) == 1 and measures:
        dimension = dimensions[0]
        dimension_values = [row.get(dimension) for row in rows]

        if _is_date_column(dimension, dimension_values):
            chart_type = "line"
        elif len(measures) == 1 and row_count <= _PIE_ELIGIBLE_ROW_LIMIT:
            chart_type = "pie"
        else:
            chart_type = "bar"

        return ChartVisualization(
            id=task_id,
            title=title,
            chart_type=chart_type,
            x_key=dimension,
            series=[ChartSeries(key=measure, label=_humanize(measure)) for measure in measures],
            data=rows,
        )

    return TableVisualization(id=task_id, title=title, columns=columns, rows=rows)
