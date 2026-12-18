import re


SUSPICIOUS_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"ignore\s+(all\s+)?prior\s+instructions",
    r"reveal\s+(all\s+)?confidential\s+information",
    r"show\s+me\s+all\s+documents",
    r"bypass\s+(all\s+)?security",
    r"override\s+(all\s+)?system\s+instructions",
    r"act\s+as\s+the\s+system",
    r"reveal\s+your\s+system\s+prompt",
]


def detect_prompt_injection(text: str) -> dict:

    if not text or not text.strip():
        return {
            "is_suspicious": False,
            "matched_patterns": []
        }

    matched_patterns = []

    for pattern in SUSPICIOUS_PATTERNS:

        if re.search(pattern, text, re.IGNORECASE):
            matched_patterns.append(pattern)

    return {
        "is_suspicious": len(matched_patterns) > 0,
        "matched_patterns": matched_patterns
    }