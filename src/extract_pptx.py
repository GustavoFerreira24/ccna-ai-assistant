from pathlib import Path
from pptx import Presentation
from statistics import median


def clean_text(text: str) -> str:
    lines = []

    for line in text.splitlines():
        cleaned_line = " ".join(line.split())

        if cleaned_line:
            lines.append(cleaned_line)

    return "\n".join(lines)



def extract_slides(
    file_path: Path,
    start_slide: int = 1,
    excluded_slides: set[int] = frozenset(),
) -> list[dict]:
    presentation = Presentation(file_path)
    documents = []

    for slide_number, slide in enumerate(presentation.slides, start=1):
        if slide_number < start_slide or slide_number in excluded_slides:
            continue

        text_parts = []

        for shape in slide.shapes:
            if shape.has_text_frame:
                text_parts.append(shape.text)

            elif shape.has_table:
                for row in shape.table.rows:
                    cells = [cell.text for cell in row.cells]
                    text_parts.append(" | ".join(cells))

        text = clean_text("\n".join(text_parts))

        if text:
            documents.append({
                "source": file_path.name,
                "slide_number": slide_number,
                "text": text,
            })

    return documents


if __name__ == "__main__":
    file_path = (
        Path(__file__).resolve().parent.parent
        / "data"
        / "documents"
        / "private"
        / "ITN_Module_1.pptx"
    )

    documents = extract_slides(file_path, start_slide=12)

    print(f"Extracted {len(documents)} slides.\n")

    
    lengths = [len(doc["text"]) for doc in documents]

    print("\n--- Slide Length Analysis ---")
    print(f"Minimum: {min(lengths)} characters")
    print(f"Median: {median(lengths):.0f} characters")
    print(f"Maximum: {max(lengths)} characters")

    print(f"\nSlides under 200 characters: {sum(n < 200 for n in lengths)}")
    print(f"Slides over 800 characters: {sum(n > 800 for n in lengths)}")

    print("\nTop 5 longest slides:")
    for doc in sorted(
        documents,
        key=lambda d: len(d["text"]),
        reverse=True
    )[:5]:
        print(f"Slide {doc['slide_number']}: {len(doc['text'])} characters")

