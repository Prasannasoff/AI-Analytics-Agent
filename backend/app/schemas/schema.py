
from pydantic import BaseModel
from typing import Any


# BaseModel is provided by Pydantic.
# Inheriting from BaseModel allows us to define structured data models
# with automatic data validation, parsing and serialization.
# It converts dictionaries or JSON data into Python objects
# and supports converting those objects back into dictionaries or JSON.
class ColumnSchema(BaseModel):
    name: str
    data_type: str
    nullable: bool
    default: Any = None


class ForeignKeySchema(BaseModel):
    columns: list[str]
    references_table: str
    references_columns: list[str]


class TableSchema(BaseModel):
    columns: list[ColumnSchema]
    primary_key: list[str]
    foreign_keys: list[ForeignKeySchema]


class DatabaseSchemaResponse(BaseModel):
    tables: dict[str, TableSchema]
