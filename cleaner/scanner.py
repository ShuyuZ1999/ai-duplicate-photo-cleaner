"""File scanner — recursively find image files in a directory."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Iterator

IMAGE_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".bmp", ".gif", ".tiff", ".tif", ".webp", ".heic", ".heif",
}


def is_image(path: Path) -> bool:
    return path.suffix.lower() in IMAGE_EXTENSIONS


def scan_directory(root: str | Path, recursive: bool = True) -> list[Path]:
    """Return a sorted list of image file paths under *root*."""
    root = Path(root).expanduser().resolve()
    if not root.is_dir():
        raise FileNotFoundError(f"Directory not found: {root}")

    images: list[Path] = []
    iterator: Iterator[Path] = root.rglob("*") if recursive else root.iterdir()
    for p in iterator:
        if p.is_file() and is_image(p):
            images.append(p)

    images.sort()
    return images
