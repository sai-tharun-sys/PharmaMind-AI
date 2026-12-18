import re


# STEP 1: Define document classification rules

DOCUMENT_KEYWORDS = {

    "Clinical": [
        "clinical study",
        "study protocol",
        "inclusion criteria",
        "exclusion criteria",
        "clinical trial",
        "study objectives",
        "primary endpoint",
        "secondary endpoint",
        "informed consent"
    ],

    "Research": [
        "research findings",
        "scientific research",
        "literature review",
        "research methodology",
        "research hypothesis",
        "experimental findings",
        "scientific publication"
    ],

    "Laboratory": [
        "laboratory report",
        "experimental batches",
        "laboratory observations",
        "sample analysis",
        "analytical results",
        "test results",
        "laboratory measurements"
    ],

    "SOP": [
        "standard operating procedure",
        "operating procedure",
        "procedure number",
        "scope and responsibilities",
        "step-by-step procedure",
        "document control"
    ],

    "Regulatory": [
        "regulatory submission",
        "regulatory requirements",
        "regulatory guidance",
        "marketing authorization",
        "submission dossier",
        "regulatory authority"
    ]
}


# STEP 2: Normalize extracted document text
def normalize_text(text: str) -> str:

    text = text.lower()

    text = re.sub(r"\s+", " ", text)

    return text.strip()


# STEP 3: Classify document
def classify_document(text: str):

    if not text or not text.strip():

        return {
            "document_category": "Unknown",
            "confidence": 0.0,
            "matched_keywords": [],
            "status": "needs_review"
        }

    normalized_text = normalize_text(text)

    category_scores = {}

    matched_keywords = {}

    # STEP 4: Calculate keyword scores
    for category, keywords in DOCUMENT_KEYWORDS.items():

        matches = []

        for keyword in keywords:

            if keyword in normalized_text:

                matches.append(keyword)

        category_scores[category] = len(matches)

        matched_keywords[category] = matches

    # STEP 5: Find the category with the highest score
    best_category = max(
        category_scores,
        key=category_scores.get
    )

    best_score = category_scores[best_category]

    # STEP 6: Calculate a simple confidence indicator
    if best_score == 0:

        return {
            "document_category": "Unknown",
            "confidence": 0.0,
            "matched_keywords": [],
            "status": "needs_review"
        }

    # A simple heuristic, not a statistically calibrated probability.
    confidence = min(best_score / 4, 1.0)

    # STEP 7: Check for ambiguous classification
    sorted_scores = sorted(
        category_scores.values(),
        reverse=True
    )

    if len(sorted_scores) > 1:

        second_best_score = sorted_scores[1]

    else:

        second_best_score = 0

    if best_score == second_best_score:

        return {
            "document_category": "Unknown",
            "confidence": confidence,
            "matched_keywords": matched_keywords[best_category],
            "status": "needs_review"
        }

    # STEP 8: Return classification result
    return {
        "document_category": best_category,
        "confidence": round(confidence, 2),
        "matched_keywords": matched_keywords[best_category],
        "status": "classified"
    }