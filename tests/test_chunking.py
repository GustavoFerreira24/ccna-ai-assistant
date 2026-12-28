import pymupdf
from pptx import Presentation
from pptx.util import Inches

from src.chunking import chunk_by_size, chunk_by_slide, load_chunks


def test_chunk_by_slide():
    documents = [
        {
            "source": "networking.pptx",
            "slide_number": 3,
            "text": "A LAN connects devices in a limited area."
        },
        {
            "source": "networking.pptx",
            "slide_number": 4,
            "text": "A WAN connects networks over large areas."
        }
    ]

    chunks = chunk_by_slide(documents)

    assert len(chunks) == 2
    assert chunks[0]["chunk_id"] == "networking.pptx::slide-3"
    assert chunks[0]["source"] == "networking.pptx"
    assert chunks[0]["location"] == "slide 3"
    assert chunks[0]["text"] == documents[0]["text"]


def test_empty_slides_are_skipped():
    documents = [
        {
            "source": "networking.pptx",
            "slide_number": 1,
            "text": "   "
        },
        {
            "source": "networking.pptx",
            "slide_number": 2,
            "text": "Network Components"
        }
    ]

    chunks = chunk_by_slide(documents)

    assert len(chunks) == 1
    assert chunks[0]["location"] == "slide 2"


def test_chunk_by_size_overlaps_and_keeps_every_word():
    words = [f"w{i}" for i in range(10)]
    documents = [{"source": "book.pdf", "page_number": 7, "text": " ".join(words)}]

    chunks = chunk_by_size(documents, size=5, overlap=2)

    assert [chunk["text"] for chunk in chunks] == [
        "w0 w1 w2 w3 w4",
        "w3 w4 w5 w6 w7",
        "w6 w7 w8 w9",
    ]
    assert chunks[1]["chunk_id"] == "book.pdf::page-7-2"
    assert chunks[1]["location"] == "page 7"


def test_chunk_by_size_keeps_short_page_whole():
    documents = [{"source": "book.pdf", "page_number": 1, "text": "Short page"}]

    assert [c["text"] for c in chunk_by_size(documents, size=5, overlap=2)] == ["Short page"]


def save_deck(path, text):
    path.parent.mkdir(exist_ok=True)
    presentation = Presentation()
    slide = presentation.slides.add_slide(presentation.slide_layouts[6])
    slide.shapes.add_textbox(Inches(1), Inches(1), Inches(5), Inches(1)).text = text
    presentation.save(path)


def test_load_chunks_reads_subfolders_and_skips_exported_pdfs(tmp_path):
    course = tmp_path / "course"
    course.mkdir()

    with pymupdf.open() as pdf:
        pdf.new_page().insert_text((72, 72), "PDF text")
        pdf.save(tmp_path / "book.pdf")
        pdf.save(course / "deck.pdf")

    save_deck(course / "deck.pptx", "Slide text")
    (tmp_path / ".gitkeep").touch()

    assert [(c["source"], c["location"], c["text"]) for c in load_chunks(tmp_path)] == [
        ("book.pdf", "page 1", "PDF text"),
        ("deck.pptx", "slide 1", "Slide text"),
    ]


def test_load_chunks_gives_different_ids_to_files_with_the_same_name(tmp_path):
    save_deck(tmp_path / "course-1" / "deck.pptx", "First")
    save_deck(tmp_path / "course-2" / "deck.pptx", "Second")

    chunks = load_chunks(tmp_path)

    assert [chunk["text"] for chunk in chunks] == ["First", "Second"]
    assert chunks[0]["chunk_id"] != chunks[1]["chunk_id"]


def test_load_chunks_ignores_office_lock_files(tmp_path):
    save_deck(tmp_path / "deck.pptx", "Slide text")
    (tmp_path / "~$deck.pptx").write_bytes(b"not a presentation")

    assert [chunk["text"] for chunk in load_chunks(tmp_path)] == ["Slide text"]
