from pydantic import BaseModel, Field


class HybridSearchRequest(BaseModel):

    query: str = Field(min_length=2)

    document_id: int = Field(ge=1)

    top_k: int = Field(default=5, ge=1, le=20)

    candidate_k: int = Field(default=9, ge=1, le=50)


class HybridSearchResult(BaseModel):

    chunk_id: int
    document_id: int
    chunk_index: int
    chunk_text: str

    bm25_score: float | None = None
    semantic_score: float | None = None

    rrf_score: float


class HybridSearchResponse(BaseModel):

    query: str
    results_found: int
    results: list[HybridSearchResult]