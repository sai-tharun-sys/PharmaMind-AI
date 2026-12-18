from langchain_core.tools import tool

from app.services.rag_service import answer_research_question


# Create research tools for a specific document
def build_research_tools(document_id: int):

    # TOOL 1: Search research documents using RAG
    @tool
    def search_research_documents(question: str) -> str:
        """
        Search the selected pharmaceutical research document.

        Uses Elasticsearch BM25, FAISS semantic search,
        Reciprocal Rank Fusion, and RAG answer generation.

        Returns an evidence-based answer with source citations.
        """

        print("\nRAG Research Search Executed.")
        print("Document ID:", document_id)

        try:

            # Execute the existing RAG service
            result = answer_research_question(
                question=question,
                document_id=document_id,
                top_k=5,
                candidate_k=9
            )

            # Check whether relevant information was found
            if result["retrieved_chunks"] == 0:

                return (
                    f"No relevant information was found "
                    f"in document {document_id}."
                )

            # Extract the generated answer
            answer = result["answer"]

            # Extract citation information
            citations = result["citations"]

            citation_valid = result["citation_valid"]

            # Prepare source information
            sources = []

            for source in result["sources"]:

                sources.append(
                    f"[chunk_id:{source['chunk_id']}] "
                    f"Document ID: {source['document_id']}, "
                    f"Chunk Index: {source['chunk_index']}"
                )

            source_information = "\n".join(sources)

            # Format the final tool response
            tool_output = f"""
RESEARCH ANSWER:

{answer}

ORIGINAL DOCUMENT EVIDENCE:

{result["context"]}

RETRIEVED SOURCES:

{source_information}

CITATION INFORMATION:

Citations: {citations}
Citation references valid: {citation_valid}

Retrieved chunks: {result['retrieved_chunks']}

IMPORTANT:
The answer is generated from retrieved document content.
Citation validation confirms that cited chunk IDs were retrieved.
It does not establish scientific accuracy.
"""

            print(
                f"Successfully retrieved "
                f"{result['retrieved_chunks']} chunks."
            )

            return tool_output

        except Exception:

            print("RAG research search failed.")

            return (
                "Research search failed. "
                "The requested information could not be retrieved."
            )

    # TOOL 2: Retrieve PharmaMind platform information
    @tool
    def get_pharmamind_information(question: str) -> str:
        """
        Retrieve information about the PharmaMind AI platform.
        """

        print("\nPharmaMind Information Tool Executed.")

        return (
            "PharmaMind AI is an enterprise pharmaceutical "
            "research intelligence platform built using "
            "Python, FastAPI, PostgreSQL, FAISS, Elasticsearch, "
            "LangChain, and LangGraph."
        )

    # Register research tools
    return [
        search_research_documents,
        get_pharmamind_information
    ]