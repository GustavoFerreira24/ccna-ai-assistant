import re
from pathlib import Path

from pptx import Presentation

# Slides that only announce a video or an exercise, e.g. "Packet Tracer - Basic Setup".
ACTIVITY_TITLE = re.compile(r"(video|lab|packet tracer|class activity)\s*[-–]", re.IGNORECASE)


def clean_text(text: str) -> str:
    lines = []

    for line in text.splitlines():
        cleaned_line = " ".join(line.split())

        if cleaned_line:
            lines.append(cleaned_line)

    return "\n".join(lines)



def first_study_slide(slides) -> int:
    """Skip the instructor notes: they come before a cover slide near the start of the deck."""
    covers = [
        number
        for number, slide in enumerate(slides, start=1)
        if "Title Slide" in slide.slide_layout.name and number <= len(slides) / 2
    ]
    return max(covers, default=0) + 1


def has_study_content(slide, text: str) -> bool:
    is_hidden = slide._element.get("show") == "0"
    is_section_title = any(
        name in slide.slide_layout.name for name in ("Title Slide", "Section Header", "Segue")
    )
    # The title is on the first line or, below the section name, on the second.
    is_activity = any(ACTIVITY_TITLE.match(line) for line in text.splitlines()[:2])

    return bool(text) and not (is_hidden or is_section_title or is_activity)


def extract_slides(file_path: Path) -> list[dict]:
    slides = Presentation(file_path).slides
    start_slide = first_study_slide(slides)
    documents = []

    for slide_number, slide in enumerate(slides, start=1):
        if slide_number < start_slide:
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

        if has_study_content(slide, text):
            documents.append({
                "source": file_path.name,
                "slide_number": slide_number,
                "text": text,
            })

    return documents
