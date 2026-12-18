from app.core.elasticsearch_client import es


INDEX_NAME = "pharmamind_chunks"


def search_by_keyword(
    query: str,
    top_k: int = 5,
    document_id: int | None = None
):
    """
    Search Elasticsearch using BM25.

    If document_id is provided, search only within
    that specific document.
    """

    # Base keyword search
    search_query = {
        "match": {
            "chunk_text": query
        }
    }

    # Apply document-level filtering inside Elasticsearch
    if document_id is not None:

        search_query = {
            "bool": {
                "must": [
                    {
                        "match": {
                            "chunk_text": query
                        }
                    }
                ],
                "filter": [
                    {
                        "term": {
                            "document_id": document_id
                        }
                    }
                ]
            }
        }

    # Execute search
    response = es.search(
        index=INDEX_NAME,
        query=search_query,
        size=top_k
    )

    results = []

    for hit in response["hits"]["hits"]:

        source = hit["_source"]

        results.append({
            "chunk_id": source["chunk_id"],
            "document_id": source["document_id"],
            "chunk_index": source["chunk_index"],
            "score": hit["_score"],
            "chunk_text": source["chunk_text"]
        })

    return results