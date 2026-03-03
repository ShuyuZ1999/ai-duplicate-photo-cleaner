"""Tests for the comparator module."""

from pathlib import Path

import pytest
from PIL import Image

from cleaner.comparator import cosine_similarity, refine_candidates


@pytest.fixture
def duplicate_pair(tmp_path: Path):
    img = Image.new("RGB", (200, 200), color="purple")
    p1 = tmp_path / "dup1.png"
    p2 = tmp_path / "dup2.png"
    img.save(p1)
    img.save(p2)
    return p1, p2


def test_cosine_similarity():
    import numpy as np
    a = np.array([1.0, 0.0])
    b = np.array([1.0, 0.0])
    assert cosine_similarity(a, b) == pytest.approx(1.0)


def test_refine_confirms_identical(duplicate_pair):
    p1, p2 = duplicate_pair
    candidates = [(p1, p2, 0)]
    confirmed = refine_candidates(candidates, threshold=0.9)
    assert len(confirmed) == 1
    assert confirmed[0][2] > 0.99
