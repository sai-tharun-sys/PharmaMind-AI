from app.agents.research_specialist import research_specialist_graph


# STEP 1: Define the research request
initial_state = {
    "question": "What are the main findings of this research report?",
    "document_id": 6,
    "top_k": 5,
    "candidate_k": 9,

    "answer": "",
    "sources": [],
    "retrieved_chunks": 0,
    "citations": [],
    "citation_valid": False,
    "invalid_citations": [],
    "error": ""
}


# STEP 2: Execute the Research Agent
print("\n========== PHARMAMIND RESEARCH AGENT ==========")

result = research_specialist_graph.invoke(initial_state)


# STEP 3: Display the final answer
print("\n========== RESEARCH RESULT ==========")

print("\nQuestion:")
print(result["question"])

print("\nDocument ID:")
print(result["document_id"])

print("\nGenerated Answer:")
print(result["answer"])

print("\nRetrieved Chunks:")
print(result["retrieved_chunks"])

print("\nSources:")
for source in result["sources"]:
    print(source)

print("\nCitations:")
print(result["citations"])

print("\nCitation Valid:")
print(result["citation_valid"])

print("\nInvalid Citations:")
print(result["invalid_citations"])

print("\nError:")
print(result["error"])