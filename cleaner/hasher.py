"""Perceptual hashing engine — fast coarse duplicate detection via pHash."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Tuple

import imagehash
from PIL import Image


def compute_phash(path: Path, hash_size: int = 16) -> imagehash.ImageHash | None:
    """Compute the perceptual hash for a single image.

    Returns None when the file cannot be opened.
    """
    try:
        with Image.open(path) as img:
            return imagehash.phash(img, hash_size=hash_size)
    except Exception:
        return None


def compute_hashes(paths: list[Path], hash_size: int = 16) -> Dict[Path, imagehash.ImageHash]:
    """Compute perceptual hashes for many images (sequential, kept simple)."""
    results: Dict[Path, imagehash.ImageHash] = {}
    for p in paths:
        h = compute_phash(p, hash_size=hash_size)
        if h is not None:
            results[p] = h
    return results


def find_hash_candidates(
    hashes: Dict[Path, imagehash.ImageHash],
    max_distance: int = 12,
) -> list[Tuple[Path, Path, int]]:
    """Return pairs whose Hamming distance is ≤ *max_distance*.

    This is the Stage-1 coarse filter.
    """
    paths = list(hashes.keys())
    candidates: list[Tuple[Path, Path, int]] = []
    for i in range(len(paths)):
        for j in range(i + 1, len(paths)):
            dist = hashes[paths[i]] - hashes[paths[j]]
            if dist <= max_distance:
                candidates.append((paths[i], paths[j], dist))
    return candidates
