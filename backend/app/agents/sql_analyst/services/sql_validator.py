
import sqlglot
from sqlglot import exp


class SQLValidator:

    def validate(self, sql: str):

        statements = sqlglot.parse(sql, read="postgres")

        if len(statements) != 1 or statements[0] is None:
            raise ValueError("Only one SQL statement is allowed")

        query = statements[0]

        # Allow SELECT queries, including CTEs and UNION operations.
        if not isinstance(query, exp.Query):
            raise ValueError("Only SELECT queries are allowed")

        # Prevent SELECT INTO.
        if query.find(exp.Into):
            raise ValueError("SELECT INTO is not allowed")

        return query.sql(dialect="postgres")
