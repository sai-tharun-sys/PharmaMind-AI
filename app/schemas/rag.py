from pydantic import BaseModel, Field


class RAGRequest(BaseModel):

    question: str = Field(min_length=3)

    document_id: int = Field(ge=1)

    top_k: int = Field(default=5, ge=1, le=20)

    candidate_k: int = Field(default=9, ge=1, le=50)


class RAGSource(BaseModel):

    chunk_id: int

    document_id: int

    chunk_index: int


class RAGResponse(BaseModel):

    answer: str

    sources: list[RAGSource]

    retrieved_chunks: int

    citations: list[int]

    citation_valid: bool

    invalid_citations: list[int]