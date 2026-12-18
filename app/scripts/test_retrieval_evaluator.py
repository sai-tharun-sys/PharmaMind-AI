from app.evaluation.retrieval_evaluator import (
    calculate_recall,
    calculate_precision
)

expected_chunks = [6, 7]

retrieved_chunks = [6, 9, 10]

recall = calculate_recall(
    expected_chunks,
    retrieved_chunks
)

precision = calculate_precision(
    expected_chunks,
    retrieved_chunks
)

print("Retrieval Evaluation Results")

print(f"Recall: {recall:.2%}")

print(f"Precision: {precision:.2%}")