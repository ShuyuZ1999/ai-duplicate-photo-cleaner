"""Quality scorer — decide which duplicate to keep."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Dict, List

from PIL import Image


def _resolution_score(path: Path) -> float:
    """Higher resolution → higher score (normalised 0-1 within a group)."""
    try:
        with Image.open(path) as img:
            return float(img.width * img.height)
    except Exception:
        return 0.0


def _filesize_score(path: Path) -> float:
    """File size in bytes (raw, normalised later)."""
    try:
        return float(os.path.getsize(path))
    except Exception:
        return 0.0


def _color_depth_score(path: Path) -> float:
    """Bit depth proxy: number of channels × bits."""
    try:
        with Image.open(path) as img:
            mode_bits = {"1": 1, "L": 8, "P": 8, "RGB": 24, "RGBA": 32, "CMYK": 32, "I": 32, "F": 32}
            return float(mode_bits.get(img.mode, 24))
    except Exception:
        return 24.0


def _exif_completeness(path: Path) -> float:
    """Number of EXIF tags present (more = better)."""
    try:
        with Image.open(path) as img:
            exif = img.getexif()
            return float(len(exif)) if exif else 0.0
    except Exception:
        return 0.0


def _normalise(values: List[float]) -> List[float]:
    """Min-max normalise a list of floats to [0, 1]."""
    lo, hi = min(values), max(values)
    if hi == lo:
        return [1.0] * len(values)
    return [(v - lo) / (hi - lo) for v in values]


def score_group(group: List[Path]) -> Dict[Path, float]:
    """Return a quality score ∈ [0, 1] for each path in a duplicate group.

    Weights: resolution 40%, file size 25%, color depth 20%, EXIF 15%.
    """
    res = [_resolution_score(p) for p in group]
    fs = [_filesize_score(p) for p in group]
    cd = [_color_depth_score(p) for p in group]
    ex = [_exif_completeness(p) for p in group]

    res_n = _normalise(res)
    fs_n = _normalise(fs)
    cd_n = _normalise(cd)
    ex_n = _normalise(ex)

    scores: Dict[Path, float] = {}
    for i, p in enumerate(group):
        scores[p] = 0.40 * res_n[i] + 0.25 * fs_n[i] + 0.20 * cd_n[i] + 0.15 * ex_n[i]
    return scores


def pick_best(group: List[Path]) -> Path:
    """Return the path with the highest quality score in the group."""
    scores = score_group(group)
    return max(scores, key=scores.get)  # type: ignore[arg-type]
