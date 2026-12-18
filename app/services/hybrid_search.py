from app.services.keyword_search import search_by_keyword
from app.services.vector_store import search_similar_chunks


def hybrid_search(
    query: str,
    document_id: int,
    top_k: int = 5,
    candidate_k: int = 9,
    rrf_k: int = 60
):
    """
    Perform document-filtered hybrid search using:
    1. Elasticsearch BM25
    2. FAISS semantic similarity
    3. Reciprocal Rank Fusion (RRF)
    """

    # Step 1: Search only inside the requested document
    keyword_results = search_by_keyword(
        query=query,
        top_k=candidate_k,
        document_id=document_id
    )

    # Step 2: Search only inside the requested document
    semantic_results = search_similar_chunks(
        query=query,
        top_k=candidate_k,
        document_id=document_id
    )

    # Step 3: Combine search results
    fused_results = {}

    # Step 4: Process Elasticsearch results
    for rank, result in enumerate(keyword_results, start=1):

        chunk_id = result["chunk_id"]

        if chunk_id not in fused_results:
            fused_results[chunk_id] = {
                "chunk_id": chunk_id,
                "document_id": result["document_id"],
                "chunk_index": result["chunk_index"],
                "chunk_text": result["chunk_text"],
                "bm25_score": None,
                "semantic_score": None,
                "rrf_score": 0.0
            }

        fused_results[chunk_id]["bm25_score"] = result["score"]

        fused_results[chunk_id]["rrf_score"] += (
            1 / (rrf_k + rank)
        )

    # Step 5: Process FAISS results
    for rank, result in enumerate(semantic_results, start=1):

        chunk_id = result["chunk_id"]

        if chunk_id not in fused_results:
            fused_results[chunk_id] = {
                "chunk_id": chunk_id,
                "document_id": result["document_id"],
                "chunk_index": result["chunk_index"],
                "chunk_text": result["chunk_text"],
                "bm25_score": None,
                "semantic_score": None,
                "rrf_score": 0.0
            }

        fused_results[chunk_id]["semantic_score"] = (
            result["similarity_score"]
        )

        fused_results[chunk_id]["rrf_score"] += (
            1 / (rrf_k + rank)
        )

    # Step 6: Rank combined results
    ranked_results = sorted(
        fused_results.values(),
        key=lambda item: item["rrf_score"],
        reverse=True
    )

    # Step 7: Return top results
    return ranked_results[:top_k]