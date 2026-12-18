from app.services.vector_store import (
    build_vector_index,
    search_similar_chunks
)


# Step 1: Build vector index
build_vector_index()


# Step 2: Search using natural language
results = search_similar_chunks(
    query="What are the skills and experience of the candidate?",
    top_k=3
)


# Step 3: Display results
for result in results:

    print("\nSearch Result:")

    print("Document ID:", result["document_id"])

    print("Chunk ID:", result["chunk_id"])

    print("Similarity Score:", result["similarity_score"])