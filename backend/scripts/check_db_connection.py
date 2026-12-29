from app.repositories.database_schema_repository import SchemaRepository

repository = SchemaRepository()

tables = repository.get_table_names()

print("Available tables:")
for table in tables:
    print("-", table)