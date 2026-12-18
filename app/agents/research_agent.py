import os

from typing import TypedDict

from dotenv import load_dotenv

from pathlib import Path

from langchain_openai import ChatOpenAI

from langchain_core.messages import SystemMessage

from langgraph.graph import (
    StateGraph,
    START,
    END,
    MessagesState
)

from langgraph.prebuilt import ToolNode, tools_condition

from app.agents.research_tools import build_research_tools


# =====================================================
# STEP 1: LOAD ENVIRONMENT VARIABLES
# =====================================================

BASE_DIR = Path(__file__).resolve().parents[2]

load_dotenv(BASE_DIR / ".env")


# =====================================================
# STEP 2: EXISTING BASIC RESEARCH WORKFLOW
# PRESERVED FOR YOUR PREVIOUS TEST
# =====================================================

class ResearchState(TypedDict):
    question: str
    analyzed_question: str
    retrieved_documents: list
    answer: str
    citations: list
    citation_valid: bool


def analyze_question(state: ResearchState):

    question = state["question"]

    analyzed_question = question.strip()

    print("\nQuestion Analyzer executed.")

    return {
        "analyzed_question": analyzed_question
    }


def retrieve_documents(state: ResearchState):

    print("\nDocument Retrieval executed.")

    retrieved_documents = [
        "Research finding 1: Experimental results showed improvement.",
        "Research finding 2: Additional testing is required."
    ]

    return {
        "retrieved_documents": retrieved_documents
    }


def generate_answer(state: ResearchState):

    documents = state["retrieved_documents"]

    print("\nAnswer Generation executed.")

    answer = (
        "The research report contains the following findings: "
        + " ".join(documents)
        + " [chunk_id:6] [chunk_id:7]"
    )

    return {
        "answer": answer,
        "citations": [6, 7]
    }


def validate_citations(state: ResearchState):

    citations = state["citations"]

    retrieved_chunk_ids = [6, 7]

    invalid_citations = [
        citation
        for citation in citations
        if citation not in retrieved_chunk_ids
    ]

    citation_valid = (
        len(citations) > 0
        and len(invalid_citations) == 0
    )

    print("\nCitation Validation executed.")

    return {
        "citation_valid": citation_valid
    }


workflow = StateGraph(ResearchState)

workflow.add_node("analyze_question", analyze_question)
workflow.add_node("retrieve_documents", retrieve_documents)
workflow.add_node("generate_answer", generate_answer)
workflow.add_node("validate_citations", validate_citations)

workflow.add_edge(START, "analyze_question")
workflow.add_edge("analyze_question", "retrieve_documents")
workflow.add_edge("retrieve_documents", "generate_answer")
workflow.add_edge("generate_answer", "validate_citations")
workflow.add_edge("validate_citations", END)

research_graph = workflow.compile()


# =====================================================
# STEP 3: CREATE THE LLM-BASED RESEARCH AGENT
# =====================================================

def build_research_agent(
    document_id: int,
    checkpointer,
    store,
    user_id: str
):

    # STEP 1: Check API key
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY is missing from .env"
        )

    # STEP 2: Read configured model
    model_name = os.getenv(
        "OPENAI_MODEL",
        "gpt-6-luna"
    ).strip()

    print("\nInitializing Research Agent.")
    print("Document ID:", document_id)
    print("User ID:", user_id)

    # STEP 3: Initialize LLM
    llm = ChatOpenAI(
        model=model_name,
        api_key=api_key
    )

    # STEP 4: Create document-specific tools
    research_tools = build_research_tools(document_id)

    llm_with_tools = llm.bind_tools(research_tools)

    # STEP 5: Define the Research Agent node
    def research_agent_node(state: MessagesState):

        system_prompt = SystemMessage(
            content=f"""
You are PharmaMind AI, a pharmaceutical research assistant.

Current user ID: {user_id}

Selected document ID: {document_id}

Your responsibilities:

1. Understand the researcher's question.
2. Use available tools when necessary.
3. Examine tool results before answering.
4. Do not invent research findings.
5. Clearly identify missing information.
6. Provide evidence-based responses.
7. Do not make medical or clinical decisions.

Available tools:

- search_research_documents:
  Search actual research document chunks using hybrid search.

- get_pharmamind_information:
  Retrieve information about PharmaMind AI.

When a researcher asks about scientific findings,
use search_research_documents.

Use only retrieved evidence for research conclusions.

Include exact chunk citations returned by the search tool.

If no relevant information is found, clearly say so.
"""
        )

        # Add system instructions to conversation
        messages = [system_prompt] + state["messages"]

        # Execute LLM
        response = llm_with_tools.invoke(messages)

        return {
            "messages": [response]
        }

    # STEP 6: Create LangGraph workflow
    agent_workflow = StateGraph(MessagesState)

    # Register agent node
    agent_workflow.add_node(
        "agent",
        research_agent_node
    )

    # Register tool execution node
    agent_workflow.add_node(
        "tools",
        ToolNode(research_tools)
    )

    # Connect starting point
    agent_workflow.add_edge(
        START,
        "agent"
    )

    # Route to tools when requested
    agent_workflow.add_conditional_edges(
        "agent",
        tools_condition
    )

    # Return tool results to agent
    agent_workflow.add_edge(
        "tools",
        "agent"
    )

    # STEP 7: Compile workflow with memory
    research_agent = agent_workflow.compile(
        checkpointer=checkpointer,
        store=store
    )

    return research_agent