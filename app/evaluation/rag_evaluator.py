import json

from pathlib import Path
from datetime import datetime, timezone

from app.services.rag_service import answer_research_question

from app.evaluation.retrieval_evaluator import (
    evaluate_retrieval
)

from app.evaluation.faithfulness_evaluator import (
    evaluate_faithfulness
)

from app.evaluation.relevance_evaluator import (
    evaluate_answer_relevance
)

from app.evaluation.citation_evaluator import (
    evaluate_citations
)


BASE_DIR = Path(__file__).resolve().parents[2]

DATASET_PATH = BASE_DIR / "app" / "evaluation" / "rag_dataset.json"

REPORT_DIR = BASE_DIR / ".data" / "evaluation"


def run_rag_evaluation():

    # Load evaluation dataset
    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        test_cases = json.load(file)

    evaluation_results = []

    # Process each test case
    for test_case in test_cases:

        print(f"\nEvaluating {test_case['test_id']}")

        # Execute the actual PharmaMind RAG workflow
        response = answer_research_question(
            question=test_case["question"],
            document_id=test_case["document_id"],
            top_k=5,
            candidate_k=9
        )

        # Extract actual retrieved chunk IDs
        retrieved_chunk_ids = [
            source["chunk_id"]
            for source in response["sources"]
        ]

        expected_chunk_ids = test_case["expected_chunk_ids"]

        # 1. Retrieval evaluation
        retrieval_metrics = evaluate_retrieval(
            expected_chunk_ids,
            retrieved_chunk_ids
        )

        # 2. Faithfulness evaluation
        if response["retrieved_chunks"] > 0:

            faithfulness_metrics = evaluate_faithfulness(
                context=response["context"],
                answer=response["answer"]
            )

            # 3. Answer relevance evaluation
            relevance_metrics = evaluate_answer_relevance(
                question=test_case["question"],
                answer=response["answer"]
            )

        else:

            faithfulness_metrics = {
                "faithful": False,
                "supported_claims": [],
                "unsupported_claims": [],
                "reason": "No document context was retrieved."
            }

            relevance_metrics = {
                "relevance_score": 0.0,
                "relevant": False,
                "reason": "No answer could be generated from retrieved context."
            }

        # 4. Citation evaluation
        citation_metrics = evaluate_citations(
            answer=response["answer"],
            retrieved_chunk_ids=retrieved_chunk_ids
        )

        # Combine individual results
        result = {
            "test_id": test_case["test_id"],
            "question": test_case["question"],
            "retrieval": retrieval_metrics,
            "faithfulness": faithfulness_metrics,
            "relevance": relevance_metrics,
            "citations": citation_metrics
        }

        evaluation_results.append(result)

        print("Recall:", f"{retrieval_metrics['recall']:.2%}")

        print("Precision:", f"{retrieval_metrics['precision']:.2%}")

        print("Faithful:", faithfulness_metrics["faithful"])

        print("Relevance:", relevance_metrics["relevance_score"])

        print("Citation valid:", citation_metrics["citation_valid"])

    # Calculate aggregate metrics
    total_tests = len(evaluation_results)

    if total_tests == 0:
        raise ValueError("Evaluation dataset contains no test cases.")

    average_recall = sum(
        item["retrieval"]["recall"]
        for item in evaluation_results
    ) / total_tests

    average_precision = sum(
        item["retrieval"]["precision"]
        for item in evaluation_results
    ) / total_tests

    average_relevance = sum(
        item["relevance"]["relevance_score"]
        for item in evaluation_results
    ) / total_tests

    faithfulness_rate = sum(
        item["faithfulness"]["faithful"]
        for item in evaluation_results
    ) / total_tests

    citation_validity_rate = sum(
        item["citations"]["citation_valid"]
        for item in evaluation_results
    ) / total_tests

    # Create final report
    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_test_cases": total_tests,
        "summary": {
            "average_recall": average_recall,
            "average_precision": average_precision,
            "faithfulness_rate": faithfulness_rate,
            "average_relevance": average_relevance,
            "citation_validity_rate": citation_validity_rate
        },
        "test_results": evaluation_results
    }

    # Create report directory
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    report_path = REPORT_DIR / "rag_evaluation_report.json"

    # Save report
    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\n========== RAG EVALUATION REPORT ==========")

    print("Total test cases:", total_tests)

    print(f"Average Recall: {average_recall:.2%}")

    print(f"Average Precision: {average_precision:.2%}")

    print(f"Faithfulness Rate: {faithfulness_rate:.2%}")

    print(f"Average Relevance: {average_relevance:.2%}")

    print(f"Citation Validity Rate: {citation_validity_rate:.2%}")

    print("\nReport saved at:", report_path)


if __name__ == "__main__":
    run_rag_evaluation()