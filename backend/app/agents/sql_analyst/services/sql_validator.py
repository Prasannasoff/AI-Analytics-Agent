import sqlglot
from sqlglot import exp


class SQLValidator:

    def validate(self, sql: str):

        statements = sqlglot.parse(sql, read="postgres")

        if len(statements) != 1 or statements[0] is None:
            raise ValueError("Only one SQL statement is allowed")

        query = statements[0]

        if not isinstance(query, exp.Select):
            raise ValueError("Only SELECT queries are allowed")

        if query.args.get("into"):
            raise ValueError("SELECT INTO is not allowed")

        return query.sql(dialect="postgres")
