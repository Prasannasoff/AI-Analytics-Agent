from fastapi import APIRouter

from app.schemas.schema import DatabaseSchemaResponse
from app.services.schema_service import SchemaService

router = APIRouter()

schema_service = SchemaService()


@router.get(
    "/schema",
    response_model=DatabaseSchemaResponse
)
def get_database_schema():
    return {
        "tables": schema_service.get_database_schema()
    }