from app.services.rag_service import answer_research_question


# Define our RAG evaluation questions
EVALUATION_CASES = [

    {
        "name": "Study objective and laboratory markers",

        "question": (
            "What was the objective of the NVT-204 study, "
            "and which laboratory markers were evaluated?"
        ),

        "document_id": 7,

        "expected_chunk_ids": [8],

        "required_terms": [
            "NVT-204",
            "Marker A",
            "Marker B",
            "Marker C"
        ]
    },

    {
        "name": "Research data quality checks",

        "question": (
            "Which data quality checks were considered "
            "in the fictional research report?"
        ),

        "document_id": 7,

        "expected_chunk_ids": [8],

        "required_terms": [
            "missing",
            "duplicate",
            "range validation",
            "traceability"
        ]
    },

    {
        "name": "Laboratory batch measurements",

        "question": (
            "What were the Marker B measurements "
            "for the three fictional batches?"
        ),

        "document_id": 7,

        "expected_chunk_ids": [9],

        "required_terms": [
            "8.1",
            "8.5",
            "7.8"
        ]
    }
]


def evaluate_rag():

    total_tests = len(EVALUATION_CASES)
    passed_tests = 0

    print("\nPHARMAMIND AI - RAG EVALUATION")
    print("=" * 60)

    for test_number, test_case in enumerate(
        EVALUATION_CASES,
        start=1
    ):

        print(f"\nTest {test_number}: {test_case['name']}")
        print("-" * 60)

        # Execute the RAG workflow
        response = answer_research_question(
            question=test_case["question"],
            document_id=test_case["document_id"],
            top_k=5,
            candidate_k=9
        )

        # Get retrieved chunk IDs
        retrieved_ids = {
            source["chunk_id"]
            for source in response["sources"]
        }

        # Expected chunk IDs
        expected_ids = set(test_case["expected_chunk_ids"])

        # Calculate retrieval recall
        matching_ids = retrieved_ids.intersection(expected_ids)

        retrieval_recall = (
            len(matching_ids) / len(expected_ids)
            if expected_ids else 0
        )

        # Check required information in the answer
        answer = response["answer"].lower()

        matched_terms = [
            term for term in test_case["required_terms"]
            if term.lower() in answer
        ]

        answer_completeness = (
            len(matched_terms) / len(test_case["required_terms"])
        )

        # Check citation validity
        citation_valid = response["citation_valid"]

        # Determine test result
        passed = (
            retrieval_recall == 1.0
            and answer_completeness == 1.0
            and citation_valid
        )

        if passed:
            passed_tests += 1

        # Display evaluation results
        print("Question:", test_case["question"])

        print("Expected chunks:", expected_ids)

        print("Retrieved chunks:", retrieved_ids)

        print(f"Retrieval recall: {retrieval_recall:.2%}")

        print(f"Answer completeness: {answer_completeness:.2%}")

        print("Citation valid:", citation_valid)

        print("Generated answer:", response["answer"])

        print("Test result:", "PASSED" if passed else "FAILED")

    # Overall evaluation summary
    print("\n" + "=" * 60)

    print("RAG EVALUATION SUMMARY")

    print("Total tests:", total_tests)

    print("Passed tests:", passed_tests)

    print("Failed tests:", total_tests - passed_tests)

    print(
        "Overall pass rate:",
        f"{(passed_tests / total_tests) * 100:.2f}%"
    )


if __name__ == "__main__":
    evaluate_rag()