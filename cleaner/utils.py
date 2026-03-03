"""Shared utility functions."""

from __future__ import annotations

import hashlib
from pathlib import Path


def file_md5(path: Path, chunk_size: int = 8192) -> str:
    """Return the MD5 hex-digest for a file (fast exact-match pre-check)."""
    h = hashlib.md5()
    with open(path, "rb") as f:
        while chunk := f.read(chunk_size):
            h.update(chunk)
    return h.hexdigest()


def human_size(nbytes: int | float) -> str:
    """Convert bytes to a human-readable string."""
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if abs(nbytes) < 1024:
            return f"{nbytes:.1f} {unit}"
        nbytes /= 1024
    return f"{nbytes:.1f} PB"
