import pytest

from app.repositories.duplicate_repository import cosine_similarity


def test_identical_vectors():
    assert cosine_similarity([1, 0], [1, 0]) == pytest.approx(1.0)


def test_opposite_vectors():
    assert cosine_similarity([1, 0], [-1, 0]) == pytest.approx(-1.0)


def test_orthogonal_vectors():
    assert cosine_similarity([1, 0], [0, 1]) == pytest.approx(0.0)


def test_dimension_mismatch():
    with pytest.raises(ValueError):
        cosine_similarity([1, 0], [1, 0, 1])


def test_empty_vectors():
    with pytest.raises(ValueError):
        cosine_similarity([], [])


def test_zero_magnitude_vector():
    with pytest.raises(ValueError):
        cosine_similarity([0, 0], [1, 1])

def test_invalid_threshold_above_one():
    from app.repositories.duplicate_repository import find_possible_duplicates

    with pytest.raises(ValueError, match="threshold"):
        find_possible_duplicates("claim-id", "user_001", "test-model", 1.5)


def test_invalid_negative_threshold():
    from app.repositories.duplicate_repository import find_possible_duplicates

    with pytest.raises(ValueError, match="threshold"):
        find_possible_duplicates("claim-id", "user_001", "test-model", -0.1)