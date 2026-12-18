from app.agents.research_assistant import research_assistant


# Prepare initial workflow state
initial_state = {
    "question": (
        "What was the objective of the NVT-204 study "
        "and which laboratory markers were evaluated?"
    ),
    "document_id": 7,
    "top_k": 5,
    "candidate_k": 9
}


# Execute LangGraph workflow
result = research_assistant.invoke(initial_state)


# Display the result
print("\nPHARMAMIND AI - LANGGRAPH RESEARCH ASSISTANT")
print("=" * 60)

print("\nWorkflow Status:")
print(result["status"])

print("\nGenerated Answer:")
print(result["answer"])

print("\nSource Documents:")

for source in result["sources"]:

    print("Document ID:", source["document_id"])

    print("Chunk ID:", source["chunk_id"])

    print("Chunk Index:", source["chunk_index"])

    print("--------------------------")


print("\nRetrieved Chunks:", result["retrieved_chunks"])

print("Citations:", result["citations"])

print("Citation Valid:", result["citation_valid"])