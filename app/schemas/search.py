from pydantic import BaseModel, Field


class SearchRequest(BaseModel):

    query: str = Field(
        min_length=2,
        description="Research question"
    )

    top_k: int = Field(
        default=5,
        ge=1,
        le=20
    )


class SearchResult(BaseModel):

    chunk_id: int

    document_id: int

    chunk_index: int

    similarity_score: float

    chunk_text: str


class SearchResponse(BaseModel):

    query: str

    total_results: int

    results: list[SearchResult]