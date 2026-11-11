from pathlib import Path

from src.extract_pptx import extract_slides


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
            "slide_number": document["slide_number"],
            "text": document["text"],
        }

        chunks.append(chunk)

    return chunks


if __name__ == "__main__":
    file_path = Path("data/documents/private/ITN_Module_1.pptx")

    # Title, video and lab slides reviewed manually; valid for this file only.
    excluded_slides = {
        12, 14, 16, 18, 24, 27, 33, 39,
        40, 42, 48, 53, 59, 64, 67, 68,
    }

    documents = extract_slides(
        file_path, start_slide=12, excluded_slides=excluded_slides
    )
    chunks = chunk_by_slide(documents)

    print(f"Documents extracted: {len(documents)}")
    print(f"Chunks created: {len(chunks)}")

    print("\n--- Short Chunks Analysis ---")

    for chunk in chunks:
        if len(chunk["text"]) < 200:
            print(
                f"Slide {chunk['slide_number']} "
                f"({len(chunk['text'])} chars): "
                f"{chunk['text'][:100].replace(chr(10), ' | ')}"
            )

