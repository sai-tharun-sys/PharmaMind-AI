from app.services.keyword_search import search_by_keyword


query = "clinical research study"

results = search_by_keyword(query, top_k=5)

print(f"\nSearch query: {query}")
print(f"Results found: {len(results)}")

for result in results:

    print("\n------------------------------")

    print("Chunk ID:", result["chunk_id"])
    print("Document ID:", result["document_id"])
    print("Chunk Index:", result["chunk_index"])
    print("BM25 Score:", result["score"])
    print("Text:", result["chunk_text"][:200])