import logging

from fastapi import APIRouter, HTTPException

from app.schemas.hybrid_search import (
    HybridSearchRequest,
    HybridSearchResponse
)

from app.services.hybrid_search import hybrid_search


router = APIRouter(
    prefix="/search",
    tags=["Hybrid Search"]
)


@router.post("/hybrid", response_model=HybridSearchResponse)
def run_hybrid_search(request: HybridSearchRequest):

    try:

        # Execute BM25 + FAISS + RRF
        results = hybrid_search(
        query=request.query,
        document_id=request.document_id,
        top_k=request.top_k,
        candidate_k=request.candidate_k
    )

        # Return structured search results
        return HybridSearchResponse(
            query=request.query,
            results_found=len(results),
            results=results
        )

    except FileNotFoundError as error:

        logging.exception("Search index file not found")

        raise HTTPException(
            status_code=503,
            detail="Search index is not available."
        ) from error

    except Exception as error:

        logging.exception("Hybrid search failed")

        raise HTTPException(
            status_code=500,
            detail="Hybrid search failed."
        ) from error