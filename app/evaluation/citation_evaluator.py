import re


def evaluate_citations(
    answer: str,
    retrieved_chunk_ids: list
):

    if not isinstance(answer, str) or not answer.strip():
        raise ValueError("Answer cannot be empty.")

    if not isinstance(retrieved_chunk_ids, list):
        raise ValueError(
            "Retrieved chunk IDs must be a list."
        )

    if any(
        isinstance(chunk_id, bool)
        or not isinstance(chunk_id, int)
        for chunk_id in retrieved_chunk_ids
    ):
        raise ValueError(
            "Retrieved chunk IDs must contain integers only."
        )

    # Extract citation IDs
    citation_matches = re.findall(
        r"\[chunk_id:(\d+)\]",
        answer
    )

    citations = list(dict.fromkeys(
        int(chunk_id)
        for chunk_id in citation_matches
    ))

    retrieved = set(retrieved_chunk_ids)

    # Identify invalid citations
    invalid_citations = [
        chunk_id
        for chunk_id in citations
        if chunk_id not in retrieved
    ]

    # Identify missing citations
    missing_citations = len(citations) == 0

    # Validate citation references
    citation_valid = (
        not missing_citations
        and len(invalid_citations) == 0
    )

    return {
        "citations": citations,
        "invalid_citations": invalid_citations,
        "missing_citations": missing_citations,
        "citation_valid": citation_valid
    }