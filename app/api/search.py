from fastapi import APIRouter, HTTPException
import logging

from app.schemas.search import (
    SearchRequest,
    SearchResponse
)

from app.services.vector_store import search_similar_chunks


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/search",
    tags=["Semantic Search"]
)


@router.post("/", response_model=SearchResponse)
def semantic_search(request: SearchRequest):

    try:

        # Execute semantic search
        results = search_similar_chunks(
            query=request.query,
            top_k=request.top_k
        )

        # Return search response
        return {
            "query": request.query,
            "total_results": len(results),
            "results": results
        }

    except FileNotFoundError as error:

        raise HTTPException(
            status_code=503,
            detail=str(error)
        )

    except Exception as error:

        logger.exception("Semantic search failed")

        raise HTTPException(
            status_code=500,
            detail="Semantic search failed."
        ) from error