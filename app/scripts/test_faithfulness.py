from app.evaluation.faithfulness_evaluator import (
    evaluate_faithfulness
)


context = """
The fictional research report recorded three experimental
batches. The dataset was too small to support statistical
conclusions.
"""


answer = """
The research report recorded three experimental batches.
The study demonstrated 95% treatment effectiveness.
"""


result = evaluate_faithfulness(
    context=context,
    answer=answer
)


print("\nFAITHFULNESS EVALUATION")

print("Faithful:", result["faithful"])

print("Supported claims:", result["supported_claims"])

print("Unsupported claims:", result["unsupported_claims"])

print("Reason:", result["reason"])