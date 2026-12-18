import logging

from fastapi import APIRouter, HTTPException

from app.schemas.rag import (
    RAGRequest,
    RAGResponse
)

from app.services.rag_service import answer_research_question


# Create API router
router = APIRouter(
    prefix="/rag",
    tags=["RAG"]
)


@router.post("/ask", response_model=RAGResponse)
def ask_research_question(request: RAGRequest):

    try:

        # Execute the RAG workflow
        response = answer_research_question(
            question=request.question,
            document_id=request.document_id,
            top_k=request.top_k,
            candidate_k=request.candidate_k
        )

        # Return answer and source references
        return RAGResponse(
         answer=response["answer"],
         sources=response["sources"],
         retrieved_chunks=response["retrieved_chunks"],
         citations=response["citations"],
         citation_valid=response["citation_valid"],
         invalid_citations=response["invalid_citations"]
)

    except FileNotFoundError as error:

        logging.exception("Search index not found")

        raise HTTPException(
            status_code=503,
            detail="Search service is unavailable."
        ) from error

    except Exception as error:

        logging.exception("RAG request failed")

        raise HTTPException(
            status_code=500,
            detail="RAG processing failed."
        ) from error