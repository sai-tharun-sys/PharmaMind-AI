import json

from pathlib import Path

from app.services.hybrid_search import hybrid_search

from app.evaluation.retrieval_evaluator import (
    evaluate_retrieval
)


# Locate the project root directory
BASE_DIR = Path(__file__).resolve().parents[2]

# Locate the evaluation dataset
DATASET_PATH = BASE_DIR / "app" / "evaluation" / "rag_dataset.json"


def run_evaluation():

    # Load evaluation questions
    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        test_cases = json.load(file)

    all_results = []

    # Process each evaluation question
    for test_case in test_cases:

        question = test_case["question"]

        document_id = test_case["document_id"]

        expected_chunks = test_case["expected_chunk_ids"]

        print("\nEvaluating:", test_case["test_id"])

        # Retrieve actual chunks using PharmaMind hybrid search
        retrieved_results = hybrid_search(
            query=question,
            document_id=document_id,
            top_k=5,
            candidate_k=9
        )

        # Extract chunk IDs from search results
        retrieved_chunk_ids = [
            chunk["chunk_id"]
            for chunk in retrieved_results
        ]

        # Calculate retrieval metrics
        metrics = evaluate_retrieval(
            expected_chunks,
            retrieved_chunk_ids
        )

        all_results.append(metrics)

        # Display individual results
        print("Expected chunks:", expected_chunks)

        print("Retrieved chunks:", retrieved_chunk_ids)

        print(f"Recall: {metrics['recall']:.2%}")

        print(f"Precision: {metrics['precision']:.2%}")

    # Calculate average metrics
    if all_results:

        average_recall = sum(
            result["recall"] for result in all_results
        ) / len(all_results)

        average_precision = sum(
            result["precision"] for result in all_results
        ) / len(all_results)

        print("\n========== FINAL EVALUATION REPORT ==========")

        print(f"Total test cases: {len(all_results)}")

        print(f"Average Recall: {average_recall:.2%}")

        print(f"Average Precision: {average_precision:.2%}")


if __name__ == "__main__":
    run_evaluation()