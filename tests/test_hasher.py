"""Tests for the perceptual hashing engine."""

import tempfile
from pathlib import Path

import pytest
from PIL import Image

from cleaner.hasher import compute_phash, compute_hashes, find_hash_candidates


@pytest.fixture
def sample_images(tmp_path: Path):
    """Create a pair of identical and one different image."""
    # Identical pair
    img = Image.new("RGB", (100, 100), color="red")
    p1 = tmp_path / "red1.png"
    p2 = tmp_path / "red2.png"
    img.save(p1)
    img.save(p2)

    # Different image
    diff = Image.new("RGB", (100, 100), color="blue")
    p3 = tmp_path / "blue.png"
    diff.save(p3)

    return p1, p2, p3


def test_compute_phash_returns_hash(sample_images):
    p1, _, _ = sample_images
    h = compute_phash(p1)
    assert h is not None


def test_identical_images_same_hash(sample_images):
    p1, p2, _ = sample_images
    h1 = compute_phash(p1)
    h2 = compute_phash(p2)
    assert h1 == h2


def test_different_images_different_hash(sample_images):
    p1, _, p3 = sample_images
    h1 = compute_phash(p1)
    h3 = compute_phash(p3)
    assert h1 != h3


def test_compute_phash_nonexistent():
    h = compute_phash(Path("/nonexistent/image.png"))
    assert h is None


def test_find_hash_candidates(sample_images):
    p1, p2, p3 = sample_images
    hashes = compute_hashes([p1, p2, p3])
    candidates = find_hash_candidates(hashes, max_distance=0)
    # p1 and p2 are identical → should be a candidate
    pairs = {(a.name, b.name) for a, b, _ in candidates}
    assert ("red1.png", "red2.png") in pairs or ("red2.png", "red1.png") in pairs
