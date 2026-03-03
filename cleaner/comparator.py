"""Comparator — refine Stage-1 candidates using deep learning embeddings."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Tuple

import numpy as np

from .embedder import compute_embeddings


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """Cosine similarity between two L2-normalised vectors (= dot product)."""
    return float(np.dot(a, b))


def refine_candidates(
    candidates: list[Tuple[Path, Path, int]],
    threshold: float = 0.92,
) -> list[Tuple[Path, Path, float]]:
    """Stage-2: compute deep embeddings for candidate pairs and filter.

    Returns confirmed duplicate pairs with their similarity score.
    """
    # Collect unique paths
    unique_paths: set[Path] = set()
    for a, b, _ in candidates:
        unique_paths.add(a)
        unique_paths.add(b)

    if not unique_paths:
        return []

    embeddings: Dict[Path, np.ndarray] = compute_embeddings(list(unique_paths))

    confirmed: list[Tuple[Path, Path, float]] = []
    for a, b, _ in candidates:
        emb_a = embeddings.get(a)
        emb_b = embeddings.get(b)
        if emb_a is None or emb_b is None:
            continue
        sim = cosine_similarity(emb_a, emb_b)
        if sim >= threshold:
            confirmed.append((a, b, sim))

    # Sort by similarity descending
    confirmed.sort(key=lambda x: x[2], reverse=True)
    return confirmed
