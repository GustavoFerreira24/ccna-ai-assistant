from src.chunking import chunk_by_slide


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
    assert chunks[0]["slide_number"] == 3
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
    assert chunks[0]["slide_number"] == 2
