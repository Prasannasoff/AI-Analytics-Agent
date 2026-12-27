
from sqlalchemy import inspect

from app.db.session import engine


# SQLAlchemy Inspector is used to examine the database structure
# dynamically without manually defining tables or columns.
# It retrieves metadata such as tables, columns, primary keys and foreign keys and store the complete the database schem information
class SchemaRepository:

    def __init__(self):
        self.inspector = inspect(engine)
        self._schema = None

    def get_database_schema(self):
        if self._schema is not None:
            return self._schema
        schema = {}

        tables = self.inspector.get_table_names()

        for table_name in tables:
            columns = self.inspector.get_columns(table_name)
            primary_key = self.inspector.get_pk_constraint(table_name)
            foreign_keys = self.inspector.get_foreign_keys(table_name)

            schema[table_name] = {
                "columns": [
                    {
                        "name": column["name"],
                        "data_type": str(column["type"]),
                        "nullable": column["nullable"],
                        "default": str(column["default"])
                        if column["default"] is not None else None
                    }
                    for column in columns
                ],
                "primary_key": primary_key.get("constrained_columns", []),
                "foreign_keys": [
                    {
                        "columns": fk["constrained_columns"],
                        "references_table": fk["referred_table"],
                        "references_columns": fk["referred_columns"]
                    }
                    for fk in foreign_keys
                ]
            }

        self._schema = schema
        return self._schema
