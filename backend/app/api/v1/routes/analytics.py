from fastapi import APIRouter, HTTPException
from sqlalchemy.exc import SQLAlchemyError

from app.schemas.request.analytics_request import QueryRequest
from app.schemas.response.analytics_response import QueryResponse
from app.services.analytics_service import QueryService

router = APIRouter()

query_service = QueryService()


@router.post("/query", response_model=QueryResponse)
def process_query(request: QueryRequest):

    try:
        return query_service.process_query(request.question, str(request.thread_id))

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except SQLAlchemyError:
        raise HTTPException(
            status_code=500,
            detail="Database query execution failed"
        )
