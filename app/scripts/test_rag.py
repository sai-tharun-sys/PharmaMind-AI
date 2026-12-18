from app.services.rag_service import answer_research_question


# Select our fictional research document
DOCUMENT_ID = 7


# Define the researcher's question
question = (
    "What was the objective of the NVT-204 "
    "study, and which laboratory markers "
    "were evaluated?"
)


# Execute the RAG workflow
response = answer_research_question(
    question=question,
    document_id=DOCUMENT_ID,
    top_k=5,
    candidate_k=9
)


# Display the answer
print("\nPharmaMind AI Answer")
print("=" * 50)

print(response["answer"])


# Display source information
print("\nSource Documents")
print("=" * 50)

for source in response["sources"]:

    print("Document ID:", source["document_id"])

    print("Chunk ID:", source["chunk_id"])

    print("Chunk Index:", source["chunk_index"])

    print("--------------------------")


print(
    "\nTotal retrieved chunks:",
    response["retrieved_chunks"]
)