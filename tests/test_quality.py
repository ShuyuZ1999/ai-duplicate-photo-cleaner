"""Tests for the quality scorer."""

from pathlib import Path

import pytest
from PIL import Image

from cleaner.quality import score_group, pick_best


@pytest.fixture
def quality_images(tmp_path: Path):
    # High-res image
    hi = Image.new("RGB", (4000, 3000), color="white")
    p_hi = tmp_path / "highres.png"
    hi.save(p_hi)

    # Low-res image
    lo = Image.new("RGB", (200, 150), color="white")
    p_lo = tmp_path / "lowres.png"
    lo.save(p_lo)

    return p_hi, p_lo


def test_higher_res_scores_higher(quality_images):
    p_hi, p_lo = quality_images
    scores = score_group([p_hi, p_lo])
    assert scores[p_hi] > scores[p_lo]


def test_pick_best_returns_higher_res(quality_images):
    p_hi, p_lo = quality_images
    best = pick_best([p_hi, p_lo])
    assert best == p_hi
