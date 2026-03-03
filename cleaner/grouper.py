"""Grouper — cluster confirmed duplicate pairs into groups via Union-Find."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Tuple


class UnionFind:
    """Simple Union-Find (disjoint set) structure."""

    def __init__(self) -> None:
        self._parent: Dict[Path, Path] = {}

    def find(self, x: Path) -> Path:
        if x not in self._parent:
            self._parent[x] = x
        while self._parent[x] != x:
            self._parent[x] = self._parent[self._parent[x]]
            x = self._parent[x]
        return x

    def union(self, a: Path, b: Path) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self._parent[ra] = rb


def group_duplicates(
    pairs: list[Tuple[Path, Path, float]],
) -> List[List[Path]]:
    """Given a list of confirmed duplicate pairs, return groups of duplicates.

    Each group contains ≥ 2 paths.  Groups are sorted largest-first.
    """
    uf = UnionFind()
    for a, b, _ in pairs:
        uf.union(a, b)

    clusters: Dict[Path, List[Path]] = {}
    all_paths = {p for a, b, _ in pairs for p in (a, b)}
    for p in all_paths:
        root = uf.find(p)
        clusters.setdefault(root, []).append(p)

    groups = [sorted(v) for v in clusters.values() if len(v) >= 2]
    groups.sort(key=len, reverse=True)
    return groups
