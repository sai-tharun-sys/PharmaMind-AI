from app.evaluation.relevance_evaluator import (
    evaluate_answer_relevance
)


question = """
What were the limitations of the research study?
"""


answer = """
The research report discusses three experimental batches
and describes the study methodology.
"""


result = evaluate_answer_relevance(
    question=question,
    answer=answer
)


print("\nANSWER RELEVANCE EVALUATION")

print("Relevance score:", result["relevance_score"])

print("Relevant:", result["relevant"])

print("Reason:", result["reason"])