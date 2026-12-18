from pprint import pprint

from app.agents.review_agent import review_research_answer


# =====================================================
# STEP 1: PREPARE FICTIONAL DOCUMENT CONTEXT
# =====================================================

context = """
PharmaMind Fictional Research Report 6.

This is a fictional training document, not a real
pharmaceutical experiment or evidence about a medicine.

The report describes a hypothetical in-vitro exercise
involving compound NVT-204 and three laboratory batches.

Across the batches:

Marker A ranged from 11.9 to 12.7 units.
Marker B ranged from 7.8 to 8.5 units.
Marker C ranged from 3.6 to 3.9 units.

The values are invented and not experimentally validated.

The small sample cannot support statistical or clinical
conclusions.

The report does not establish efficacy, safety, or treatment
benefits.
"""


# =====================================================
# STEP 2: PREPARE RESEARCH QUESTION
# =====================================================

question = (
    "What are the main findings of research report 6?"
)


# =====================================================
# STEP 3: PREPARE A GOOD ANSWER
# =====================================================

answer = """
The fictional research report describes a hypothetical
in-vitro exercise involving NVT-204 and three laboratory
batches.

Marker A ranged from 11.9 to 12.7 units.
Marker B ranged from 7.8 to 8.5 units.
Marker C ranged from 3.6 to 3.9 units.

The report states that these values are invented and
not experimentally validated.

The small sample cannot support statistical or clinical
conclusions.

The report does not establish efficacy or safety.

[chunk_id:6] [chunk_id:7]
"""


# =====================================================
# STEP 4: DEFINE RETRIEVED CHUNK IDS
# =====================================================

retrieved_chunk_ids = [6, 7]


# =====================================================
# STEP 5: EXECUTE REVIEW SPECIALIST
# =====================================================

result = review_research_answer(

    question=question,

    answer=answer,

    context=context,

    retrieved_chunk_ids=retrieved_chunk_ids

)


# =====================================================
# STEP 6: DISPLAY REVIEW REPORT
# =====================================================

print("\n========== COMPLETE REVIEW REPORT ==========")

pprint(
    result,
    sort_dicts=False
)