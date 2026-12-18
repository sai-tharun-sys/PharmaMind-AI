import csv
import fitz

from docx import Document as DocxDocument


def extract_pdf_text(file_path: str) -> str:

    text_content = []

    with fitz.open(file_path) as pdf_document:

        for page in pdf_document:

            page_text = page.get_text()

            text_content.append(page_text)

    return "\n".join(text_content)


def extract_docx_text(file_path: str) -> str:

    document = DocxDocument(file_path)

    text_content = []

    for paragraph in document.paragraphs:

        text_content.append(paragraph.text)

    for table in document.tables:

        for row in table.rows:

            row_text = [
                cell.text for cell in row.cells
            ]

            text_content.append(" | ".join(row_text))

    return "\n".join(text_content)


def extract_csv_text(file_path: str) -> str:

    text_content = []

    with open(
        file_path,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as csv_file:

        csv_reader = csv.reader(csv_file)

        for row in csv_reader:

            text_content.append(" | ".join(row))

    return "\n".join(text_content)