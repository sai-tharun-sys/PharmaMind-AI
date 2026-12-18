from app.services.document_classifier import classify_document


# TEST CASE 1: Clinical document
clinical_text = """
Clinical Study Protocol

Study Objectives:
Evaluate the safety and tolerability of the compound.

Inclusion Criteria:
Participants must satisfy study requirements.

Exclusion Criteria:
Participants who meet specified exclusion conditions
will not be enrolled.

Primary Endpoint:
Evaluate the primary study outcome.
"""


# TEST CASE 2: Research document
research_text = """
Scientific Research Report

Research Methodology:
The research team conducted an experimental study.

Research Findings:
The experimental findings showed improvement.

Literature Review:
Previous scientific publications were reviewed.
"""


# TEST CASE 3: Laboratory document
laboratory_text = """
Laboratory Report

Experimental Batches:
Three experimental batches were recorded.

Laboratory Observations:
Samples were evaluated using laboratory measurements.

Analytical Results:
The sample analysis produced the recorded results.
"""


# TEST CASE 4: SOP document
sop_text = """
Standard Operating Procedure

Scope and Responsibilities:
This procedure defines employee responsibilities.

Procedure Number:
SOP-001

Step-by-Step Procedure:
Follow the documented operating procedure.
"""


# STEP 1: Store test cases
test_documents = {

    "Clinical Document": clinical_text,

    "Research Document": research_text,

    "Laboratory Document": laboratory_text,

    "SOP Document": sop_text
}


# STEP 2: Execute classification
print("\n========== PHARMAMIND DOCUMENT CLASSIFICATION ==========")

for document_name, document_text in test_documents.items():

    result = classify_document(document_text)

    print("\nDocument:", document_name)

    print("Category:", result["document_category"])

    print("Confidence:", result["confidence"])

    print("Matched Keywords:", result["matched_keywords"])

    print("Status:", result["status"])

    print("--------------------------------------")