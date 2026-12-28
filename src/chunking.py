from pathlib import Path

from src.extract_pdf import extract_pages
from src.extract_pptx import extract_slides


def chunk_by_slide(documents: list[dict]) -> list[dict]:
    # shortcut: the search model reads about 200 words, so the end of long slides is not
    # searchable; split those slides if the evaluation shows missed answers.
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

    for path in sorted(folder.rglob("*")):
        # Office creates a "~$" lock file next to each open document.
        if path.name.startswith("~$"):
            continue

        if path.suffix == ".pptx":
            file_chunks = chunk_by_slide(extract_slides(path))
        # A PDF next to a deck with the same name is an export of that deck.
        elif path.suffix == ".pdf" and not path.with_suffix(".pptx").exists():
            file_chunks = chunk_by_size(extract_pages(path))
        else:
            continue

        # Files in different subfolders can have the same name, but ids must be unique.
        subfolder = path.parent.relative_to(folder).as_posix()
        for chunk in file_chunks:
            chunk["chunk_id"] = f"{subfolder}/{chunk['chunk_id']}"
        chunks += file_chunks

    return chunks
