from fastapi import APIRouter, Query, HTTPException, Depends
from app.models.schemas import SearchResponse
from app.services.search import search_service, SearchService

router = APIRouter()

def get_search_service() -> SearchService:
    return search_service

@router.get("/search", response_model=SearchResponse)
async def search_messages(
    q: str = Query(..., min_length=1, description="Search query"),
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(10, ge=1, le=100, description="Page size"),
    service: SearchService = Depends(get_search_service)
):
    if not service.is_ready:
        raise HTTPException(status_code=503, detail="Search index is initializing")
        
    results = service.search(q, page, size)
    return results
