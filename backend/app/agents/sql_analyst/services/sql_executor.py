from fastapi.encoders import jsonable_encoder
from sqlalchemy import text

from app.db.session import engine


class SQLExecutor:

    def execute(self, sql: str):

        with engine.begin() as connection:

            # Make this transaction read-only.
            connection.exec_driver_sql("SET TRANSACTION READ ONLY")

            # Prevent queries from running indefinitely.
            connection.exec_driver_sql(
                "SET LOCAL statement_timeout = '10s'"
            )

            result = connection.execute(text(sql))

            columns = list(result.keys())
            rows = [dict(row) for row in result.mappings().all()]

            return {
                "columns": columns,
                "rows": jsonable_encoder(rows),
                "row_count": len(rows)
            }
