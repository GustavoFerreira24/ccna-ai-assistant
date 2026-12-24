from src.evaluate_retrieval import first_hit_rank


def test_first_hit_rank():
    results = [
        {"source": "other.pptx", "location": "slide 30"},
        {"source": "module.pptx", "location": "slide 30"},
    ]

    assert first_hit_rank(results, {("module.pptx", "slide 29"), ("module.pptx", "slide 30")}) == 2
    assert first_hit_rank(results, {("module.pptx", "slide 19")}) is None
