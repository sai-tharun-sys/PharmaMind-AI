from pathlib import Path
from docx import Document


# Locate project root
BASE_DIR = Path(__file__).resolve().parents[2]

# Create a folder for synthetic documents
OUTPUT_DIR = BASE_DIR / ".data" / "sample_docs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Define output file
OUTPUT_FILE = OUTPUT_DIR / "fictional_research_study.docx"


# Create a Word document
doc = Document()

doc.add_heading(
    "Fictional Clinical Research Study Summary",
    level=1
)

doc.add_paragraph(
    "IMPORTANT: This is a synthetic training document. "
    "All study names, compound names, identifiers, and "
    "information are fictional. This is not real clinical "
    "evidence or medical guidance."
)

doc.add_heading("1. Study Information", level=2)

doc.add_paragraph(
    "Study ID: PM-AI-001"
)

doc.add_paragraph(
    "Compound: PMX-101 (fictional compound)"
)

doc.add_paragraph(
    "Research Area: Pharmaceutical Research and Development"
)

doc.add_heading("2. Study Objective", level=2)

doc.add_paragraph(
    "The fictional PM-AI-001 research study was designed "
    "to evaluate the safety, tolerability, and "
    "pharmacokinetic profile of the fictional compound PMX-101."
)

doc.add_heading("3. Study Design", level=2)

doc.add_paragraph(
    "The hypothetical study uses a randomized, placebo-controlled, "
    "dose-escalation design involving four fictional participant "
    "cohorts. Each cohort undergoes a separate safety review "
    "before the next dose level is considered."
)

doc.add_heading("4. Safety Monitoring", level=2)

doc.add_paragraph(
    "The fictional research protocol describes monitoring "
    "adverse event reports, laboratory findings, vital signs, "
    "and electrocardiogram observations."
)

doc.add_heading("5. Research Outcomes", level=2)

doc.add_paragraph(
    "The hypothetical research team evaluates safety observations, "
    "tolerability findings, and pharmacokinetic measurements."
)

doc.add_heading("6. Data Management", level=2)

doc.add_paragraph(
    "Research records are maintained using coded study identifiers. "
    "Document access is restricted to authorized research personnel. "
    "Protocol deviations and document revisions are recorded "
    "for traceability."
)

doc.add_heading("7. Important Limitation", level=2)

doc.add_paragraph(
    "This document is fictional and intended exclusively "
    "for software development, search testing, and RAG training. "
    "It must not be used for clinical decisions or treatment."
)


# Save the document
doc.save(OUTPUT_FILE)

print("Synthetic research document created successfully!")
print(f"Document location: {OUTPUT_FILE}")