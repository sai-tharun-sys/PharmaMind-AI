from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from app.services.rag_service import answer_research_question


# STEP 1: Define the Research Agent state
class ResearchAgentState(TypedDict):
    question: str
    document_id: int
    top_k: int
    candidate_k: int

    answer: str
    sources: list
    retrieved_chunks: int
    citations: list
    citation_valid: bool
    invalid_citations: list
    error: str


# STEP 2: Create the Research Specialist node
def execute_research(state: ResearchAgentState):

    print("\nResearch Specialist started.")

    question = state["question"]

    document_id = state["document_id"]

    top_k = state["top_k"]

    candidate_k = state["candidate_k"]

    print("\nResearch Question:", question)

    print("Selected Document ID:", document_id)

    try:

        # Call the existing PharmaMind RAG service
        rag_result = answer_research_question(
            question=question,
            document_id=document_id,
            top_k=top_k,
            candidate_k=candidate_k
        )

        print("\nRAG execution completed.")

        return {
            "answer": rag_result["answer"],
            "sources": rag_result["sources"],
            "retrieved_chunks": rag_result["retrieved_chunks"],
            "citations": rag_result["citations"],
            "citation_valid": rag_result["citation_valid"],
            "invalid_citations": rag_result["invalid_citations"],
            "error": ""
        }

    except Exception as error:

        print("\nResearch Agent encountered an error:", error)

        return {
            "answer": "Unable to complete the research request.",
            "sources": [],
            "retrieved_chunks": 0,
            "citations": [],
            "citation_valid": False,
            "invalid_citations": [],
            "error": str(error)
        }


# STEP 3: Create the LangGraph workflow
workflow = StateGraph(ResearchAgentState)


# STEP 4: Register the Research Specialist node
workflow.add_node(
    "execute_research",
    execute_research
)


# STEP 5: Define workflow connections
workflow.add_edge(START, "execute_research")

workflow.add_edge("execute_research", END)


# STEP 6: Compile the workflow
research_specialist_graph = workflow.compile()