"""Deep learning embedding engine — ResNet50 feature extraction."""

from __future__ import annotations

from pathlib import Path
from typing import Dict

import numpy as np
import torch
from PIL import Image
from torchvision import models, transforms

# Singleton model cache
_model = None
_device = None

_transform = transforms.Compose([
    transforms.Resize(256),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
])


def _get_model() -> tuple:
    global _model, _device
    if _model is None:
        _device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        weights = models.ResNet50_Weights.DEFAULT
        base = models.resnet50(weights=weights)
        # Remove the final classification layer → 2048-d embedding
        _model = torch.nn.Sequential(*list(base.children())[:-1])
        _model.eval().to(_device)
    return _model, _device


def compute_embedding(path: Path) -> np.ndarray | None:
    """Return a 2048-d L2-normalised embedding for one image, or None on error."""
    model, device = _get_model()
    try:
        with Image.open(path) as img:
            img = img.convert("RGB")
            tensor = _transform(img).unsqueeze(0).to(device)
    except Exception:
        return None

    with torch.no_grad():
        feat = model(tensor).squeeze().cpu().numpy()

    # L2 normalise so cosine similarity = dot product
    norm = np.linalg.norm(feat)
    if norm > 0:
        feat = feat / norm
    return feat


def compute_embeddings(paths: list[Path]) -> Dict[Path, np.ndarray]:
    """Compute embeddings for a list of image paths."""
    results: Dict[Path, np.ndarray] = {}
    for p in paths:
        emb = compute_embedding(p)
        if emb is not None:
            results[p] = emb
    return results
