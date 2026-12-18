from app.evaluation.citation_evaluator import (
    evaluate_citations
)


answer = """
The study recorded three experimental batches. [chunk_id:6]

The dataset was too small for statistical conclusions. [chunk_id:7]
"""


retrieved_chunk_ids = [6, 7, 8]


result = evaluate_citations(
    answer=answer,
    retrieved_chunk_ids=retrieved_chunk_ids
)


print("\nCITATION EVALUATION")

print("Citations:", result["citations"])

print("Invalid citations:", result["invalid_citations"])

print("Citation valid:", result["citation_valid"])