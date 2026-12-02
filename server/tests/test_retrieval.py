import pytest
from retrieval import cosine_similarity, dot_product, magnitude

def test_cosine_similarity_takes_vectors_returns_correct_result():
    assert cosine_similarity([3, 4], [6, 8]) == pytest.approx(1)