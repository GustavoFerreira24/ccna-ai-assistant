import pymupdf

from src.extract_pdf import extract_pages


def test_extract_pages_skips_empty_pages(tmp_path):
    file_path = tmp_path / "sample.pdf"

    with pymupdf.open() as pdf:
        pdf.new_page().insert_text((72, 72), "A LAN connects   nearby devices.")
        pdf.new_page()
        pdf.new_page().insert_text((72, 72), "A WAN connects distant networks.")
        pdf.save(file_path)

    assert extract_pages(file_path) == [
        {"source": "sample.pdf", "page_number": 1, "text": "A LAN connects nearby devices."},
        {"source": "sample.pdf", "page_number": 3, "text": "A WAN connects distant networks."},
    ]
