from pathlib import Path

import pymupdf

from src.extract_pptx import clean_text


def extract_pages(file_path: Path) -> list[dict]:
    documents = []

    with pymupdf.open(file_path) as pdf:
        for page_number, page in enumerate(pdf, start=1):
            text = clean_text(page.get_text())

            if text:
                documents.append({
                    "source": file_path.name,
                    "page_number": page_number,
                    "text": text,
                })

    return documents
