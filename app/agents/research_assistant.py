from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from app.services.rag_service import answer_research_question


# Step 1: Define shared workflow state
class ResearchAssistantState(TypedDict, total=False):

    question: str
    document_id: int

    top_k: int
    candidate_k: int

    status: str

    answer: str
    sources: list[dict]

    retrieved_chunks: int

    citations: list[int]
    citation_valid: bool
    invalid_citations: list[int]


# Step 2: Validate the research question
def validate_request(state: ResearchAssistantState):

    question = state.get("question", "").strip()

    document_id = state.get("document_id")

    if len(question) < 3:
        raise ValueError("Research question is too short.")

    if not isinstance(document_id, int) or document_id < 1:
        raise ValueError("A valid document ID is required.")

    top_k = state.get("top_k", 5)

    candidate_k = state.get("candidate_k", 9)

    if not 1 <= top_k <= 20:
        raise ValueError("top_k must be between 1 and 20.")

    if not 1 <= candidate_k <= 50:
        raise ValueError("candidate_k must be between 1 and 50.")

    return {
        "question": question,
        "status": "validated"
    }


# Step 3: Execute the existing RAG workflow
def run_research_assistant(state: ResearchAssistantState):

    response = answer_research_question(
        question=state["question"],
        document_id=state["document_id"],
        top_k=state.get("top_k", 5),
        candidate_k=state.get("candidate_k", 9)
    )

    return {
        "answer": response["answer"],
        "sources": response["sources"],
        "retrieved_chunks": response["retrieved_chunks"],
        "citations": response["citations"],
        "citation_valid": response["citation_valid"],
        "invalid_citations": response["invalid_citations"],
        "status": "completed"
    }


# Step 4: Create the graph
workflow = StateGraph(ResearchAssistantState)


# Step 5: Register workflow nodes
workflow.add_node("validate_request", validate_request)

workflow.add_node(
    "run_research_assistant",
    run_research_assistant
)


# Step 6: Connect nodes
workflow.add_edge(START, "validate_request")

workflow.add_edge(
    "validate_request",
    "run_research_assistant"
)

workflow.add_edge("run_research_assistant", END)


# Step 7: Compile the graph
research_assistant = workflow.compile()