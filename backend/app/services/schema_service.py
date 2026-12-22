
from app.repositories.schema_repository import SchemaRepository


class SchemaService:

    def __init__(self):
        self.schema_repository = SchemaRepository()

    def get_database_schema(self):
        return self.schema_repository.get_database_schema()
