from pathlib import Path

from src.extract_pdf import extract_pages
from src.extract_pptx import extract_slides

# Slides without study content, reviewed manually. Valid for the named file only.
SLIDE_FILTERS = {
    "ITN_Module_1.pptx": {
        "start_slide": 12,
        "excluded_slides": {
            12, 14, 16, 18, 24, 27, 33, 39,
            40, 42, 48, 53, 59, 64, 67, 68,
        },
    },
}


def chunk_by_slide(documents: list[dict]) -> list[dict]:
    chunks = []

    for document in documents:
        if not document["text"].strip():
            continue

        chunk = {
            "chunk_id": (
                f"{document['source']}"
                f"::slide-{document['slide_number']}"
            ),
            "source": document["source"],
            "location": f"slide {document['slide_number']}",
            "text": document["text"],
        }

        chunks.append(chunk)

    return chunks


def chunk_by_size(documents: list[dict], size: int = 150, overlap: int = 30) -> list[dict]:
    """Split each page into chunks of `size` words, repeating `overlap` words between them."""
    chunks = []

    # shortcut: pages are split separately, so a sentence crossing two pages is cut;
    # join pages if the evaluation shows missed answers.
    for document in documents:
        words = document["text"].split()
        starts = range(0, max(len(words) - overlap, 1), size - overlap)

        for part, start in enumerate(starts, start=1):
            chunks.append({
                "chunk_id": f"{document['source']}::page-{document['page_number']}-{part}",
                "source": document["source"],
                "location": f"page {document['page_number']}",
                "text": " ".join(words[start:start + size]),
            })

    return chunks


def load_chunks(folder: Path) -> list[dict]:
    chunks = []

    for path in sorted(folder.iterdir()):
        if path.suffix == ".pptx":
            slides = extract_slides(path, **SLIDE_FILTERS.get(path.name, {}))
            chunks += chunk_by_slide(slides)
        elif path.suffix == ".pdf":
            chunks += chunk_by_size(extract_pages(path))

    return chunks
