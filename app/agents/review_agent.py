from app.evaluation.faithfulness_evaluator import (
    evaluate_faithfulness
)

from app.evaluation.relevance_evaluator import (
    evaluate_answer_relevance
)

from app.evaluation.citation_evaluator import (
    evaluate_citations
)


# =====================================================
# STEP 1: REVIEW CONFIGURATION
# =====================================================

MINIMUM_RELEVANCE_SCORE = 0.70


# =====================================================
# STEP 2: REVIEW THE RESEARCH ANSWER
# =====================================================

def review_research_answer(
    question: str,
    answer: str,
    context: str,
    retrieved_chunk_ids: list
):

    print("\n========== REVIEW SPECIALIST STARTED ==========")

    # STEP 3: Validate required inputs

    if not question or not question.strip():
        raise ValueError("Research question cannot be empty.")

    if not answer or not answer.strip():
        raise ValueError("Research answer cannot be empty.")

    if not context or not context.strip():
        raise ValueError("Document evidence cannot be empty.")

    # STEP 4: Faithfulness evaluation

    faithfulness_result = evaluate_faithfulness(
        context=context,
        answer=answer
    )

    unsupported_claims = faithfulness_result.get(
        "unsupported_claims",
        []
    )

    faithful = (
        faithfulness_result.get("faithful") is True
        and isinstance(unsupported_claims, list)
        and len(unsupported_claims) == 0
    )

    # STEP 5: Relevance evaluation

    relevance_result = evaluate_answer_relevance(
        question=question,
        answer=answer
    )

    relevance_score = relevance_result.get(
        "relevance_score",
        0
    )

    relevant = (
        relevance_result.get("relevant") is True
        and isinstance(relevance_score, (int, float))
        and not isinstance(relevance_score, bool)
        and relevance_score >= MINIMUM_RELEVANCE_SCORE
    )

    # STEP 6: Citation evaluation

    citation_result = evaluate_citations(
        answer=answer,
        retrieved_chunk_ids=retrieved_chunk_ids
    )

    citation_valid = (
        citation_result.get("citation_valid") is True
    )

    # STEP 7: Determine automated evaluation status

    checks_passed = (
        faithful
        and relevant
        and citation_valid
    )

    if checks_passed:

        review_status = "REVIEW_PASSED"

        human_review_required = True

        review_reason = (
            "Automated faithfulness, relevance, and citation "
            "checks passed. Authorized human review is still required."
        )

    else:

        review_status = "HUMAN_REVIEW_REQUIRED"

        human_review_required = True

        failed_checks = []

        if not faithful:
            failed_checks.append(
                "Faithfulness check failed."
            )

        if not relevant:
            failed_checks.append(
                "Relevance check failed."
            )

        if not citation_valid:
            failed_checks.append(
                "Citation check failed."
            )

        review_reason = " ".join(failed_checks)

    # STEP 8: Build review report

    review_report = {

        "review_status": review_status,

        "automated_checks_passed": checks_passed,

        "human_review_required": human_review_required,

        "question": question,

        "faithfulness": {
            "passed": faithful,
            "result": faithfulness_result
        },

        "relevance": {
            "passed": relevant,
            "result": relevance_result
        },

        "citations": {
            "passed": citation_valid,
            "result": citation_result
        },

        "review_reason": review_reason

    }

    # STEP 9: Display review result

    print("\n========== REVIEW SPECIALIST RESULT ==========")

    print("Review Status:", review_status)

    print("Automated Checks Passed:", checks_passed)

    print("Human Review Required:", human_review_required)

    print("Review Reason:", review_reason)

    return review_report