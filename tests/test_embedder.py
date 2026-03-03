"""Tests for the deep learning embedding engine."""

from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from cleaner.embedder import compute_embedding, compute_embeddings


@pytest.fixture
def red_image(tmp_path: Path) -> Path:
    img = Image.new("RGB", (224, 224), color="red")
    p = tmp_path / "red.png"
    img.save(p)
    return p


def test_compute_embedding_shape(red_image):
    emb = compute_embedding(red_image)
    assert emb is not None
    assert emb.shape == (2048,)


def test_embedding_is_normalised(red_image):
    emb = compute_embedding(red_image)
    assert emb is not None
    assert abs(np.linalg.norm(emb) - 1.0) < 1e-5


def test_identical_images_high_similarity(tmp_path: Path):
    img = Image.new("RGB", (224, 224), color="green")
    p1 = tmp_path / "g1.png"
    p2 = tmp_path / "g2.png"
    img.save(p1)
    img.save(p2)

    embs = compute_embeddings([p1, p2])
    sim = float(np.dot(embs[p1], embs[p2]))
    assert sim > 0.99


def test_nonexistent_returns_none():
    emb = compute_embedding(Path("/does/not/exist.png"))
    assert emb is None
