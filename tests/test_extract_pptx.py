from pptx import Presentation
from pptx.util import Inches

from src.extract_pptx import clean_text, extract_slides


def test_clean_text():
    text = "  Network Components  \n\n   Host Roles   \n"

    result = clean_text(text)

    assert result == "Network Components\nHost Roles"


BLANK, COVER, SECTION = 6, 0, 2


def add_slide(presentation, text, layout=BLANK):
    slide = presentation.slides.add_slide(presentation.slide_layouts[layout])
    slide.shapes.add_textbox(Inches(1), Inches(1), Inches(5), Inches(1)).text = text
    return slide


def test_extract_slides_reads_tables(tmp_path):
    presentation = Presentation()
    slide = presentation.slides.add_slide(presentation.slide_layouts[BLANK])
    table = slide.shapes.add_table(
        2, 2, Inches(1), Inches(1), Inches(5), Inches(2)
    ).table
    table.cell(0, 0).text = "LAN"
    table.cell(0, 1).text = "WAN"
    table.cell(1, 0).text = "Local"
    table.cell(1, 1).text = "Wide"
    presentation.save(tmp_path / "sample.pptx")

    assert extract_slides(tmp_path / "sample.pptx") == [
        {"source": "sample.pptx", "slide_number": 1, "text": "LAN | WAN\nLocal | Wide"}
    ]


def test_extract_slides_keeps_only_study_content(tmp_path):
    presentation = Presentation()
    add_slide(presentation, "Course cover", COVER)
    add_slide(presentation, "What to expect")
    add_slide(presentation, "Module cover", COVER)
    add_slide(presentation, "Networks\nLANs and WANs")
    add_slide(presentation, "Next section", SECTION)
    add_slide(presentation, "Networks\nVideo – What is a LAN?")
    add_slide(presentation, "Packet Tracer - Connect two PCs")
    add_slide(presentation, "Video Communication\nVideo needs bandwidth.")
    add_slide(presentation, "Instructor notes")._element.set("show", "0")
    add_slide(presentation, "Thank you", COVER)
    presentation.save(tmp_path / "sample.pptx")

    documents = extract_slides(tmp_path / "sample.pptx")

    assert [doc["slide_number"] for doc in documents] == [4, 8]
