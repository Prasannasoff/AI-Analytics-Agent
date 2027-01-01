from typing import Any, Literal, Annotated

from pydantic import BaseModel, ConfigDict, Field


class ChartSeries(BaseModel):

    model_config = ConfigDict(extra="forbid")

    key: str = Field(description="Data key for this series, matching a key in each data row")
    label: str = Field(description="Human-readable label for this series")


class TextVisualization(BaseModel):

    model_config = ConfigDict(extra="forbid")

    type: Literal["text"] = "text"
    id: str
    title: str
    answer: str


class ListVisualization(BaseModel):

    model_config = ConfigDict(extra="forbid")

    type: Literal["list"] = "list"
    id: str
    title: str
    items: list[Any]


class TableVisualization(BaseModel):

    model_config = ConfigDict(extra="forbid")

    type: Literal["table"] = "table"
    id: str
    title: str
    columns: list[str]
    rows: list[dict[str, Any]]


class ChartVisualization(BaseModel):

    model_config = ConfigDict(extra="forbid")

    type: Literal["chart"] = "chart"
    id: str
    title: str
    chart_type: Literal["bar", "line", "pie", "scatter"]
    x_key: str
    series: list[ChartSeries]
    data: list[dict[str, Any]]


Visualization = Annotated[
    TextVisualization | ListVisualization | TableVisualization | ChartVisualization,
    Field(discriminator="type"),
]
