from src.evaluate_retrieval import first_hit_rank


def test_first_hit_rank():
    results = [{"slide_number": 44}, {"slide_number": 30}, {"slide_number": 29}]

    assert first_hit_rank(results, {29, 30}) == 2
    assert first_hit_rank(results, {19}) is None
