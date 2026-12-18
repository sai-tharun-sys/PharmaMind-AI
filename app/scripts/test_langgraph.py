from app.agents.research_agent import research_graph


initial_state = {
    "question": "What are the main findings of research report 6?",
    "analyzed_question": "",
    "retrieved_documents": [],
    "answer": "",
    "citations": [],
    "citation_valid": False
}


result = research_graph.invoke(initial_state)


print("\n========== PHARMAMIND AI RESULT ==========")

print("\nQuestion:")
print(result["question"])

print("\nAnalyzed Question:")
print(result["analyzed_question"])

print("\nRetrieved Documents:")
for document in result["retrieved_documents"]:
    print("-", document)

print("\nGenerated Answer:")
print(result["answer"])

print("\nCitations:")
print(result["citations"])

print("\nCitation Valid:")
print(result["citation_valid"])