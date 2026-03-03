"""Reporter — generate an HTML visual report of duplicate groups."""

from __future__ import annotations

import base64
import io
from pathlib import Path
from typing import Dict, List

from jinja2 import Template
from PIL import Image

from .quality import score_group

TEMPLATE = Template("""\
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"/>
<title>AI 重复照片报告</title>
<style>
  body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
         max-width: 1200px; margin: 0 auto; padding: 20px; background: #f5f5f5; }
  h1 { text-align: center; color: #333; }
  .summary { text-align: center; color: #666; margin-bottom: 30px; }
  .group { background: white; border-radius: 12px; padding: 20px;
           margin-bottom: 20px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }
  .group h3 { color: #555; margin-top: 0; }
  .photos { display: flex; flex-wrap: wrap; gap: 16px; }
  .photo-card { border: 2px solid #ddd; border-radius: 8px; padding: 10px;
                max-width: 280px; text-align: center; }
  .photo-card.best { border-color: #4CAF50; background: #f0fff0; }
  .photo-card img { max-width: 260px; max-height: 200px; border-radius: 4px; }
  .photo-card .label { font-size: 12px; color: #888; margin-top: 6px; word-break: break-all; }
  .photo-card .score { font-weight: bold; color: #333; }
  .badge { display: inline-block; padding: 2px 8px; border-radius: 10px;
           font-size: 11px; color: white; background: #4CAF50; margin-top: 4px; }
  .badge.remove { background: #f44336; }
</style>
</head>
<body>
<h1>🖼️ AI 重复照片检测报告</h1>
<div class="summary">
  共发现 <strong>{{ total_groups }}</strong> 组重复，涉及
  <strong>{{ total_photos }}</strong> 张照片，
  可释放约 <strong>{{ savings_mb }} MB</strong> 空间
</div>
{% for group in groups %}
<div class="group">
  <h3>第 {{ loop.index }} 组 — {{ group.paths | length }} 张重复</h3>
  <div class="photos">
  {% for item in group.items %}
    <div class="photo-card {{ 'best' if item.is_best else '' }}">
      <img src="data:image/jpeg;base64,{{ item.thumb_b64 }}" alt="thumbnail"/>
      <div class="label">{{ item.name }}</div>
      <div class="score">质量分: {{ "%.2f"|format(item.score) }}</div>
      {% if item.is_best %}
        <span class="badge">✓ 保留</span>
      {% else %}
        <span class="badge remove">✗ 建议删除</span>
      {% endif %}
    </div>
  {% endfor %}
  </div>
</div>
{% endfor %}
</body>
</html>
""")


def _thumbnail_b64(path: Path, size: tuple[int, int] = (260, 200)) -> str:
    try:
        with Image.open(path) as img:
            img = img.convert("RGB")
            img.thumbnail(size)
            buf = io.BytesIO()
            img.save(buf, format="JPEG", quality=70)
            return base64.b64encode(buf.getvalue()).decode()
    except Exception:
        return ""


def generate_report(
    groups: List[List[Path]],
    output: Path | str = "report.html",
) -> Path:
    """Generate an HTML report and return the output path."""
    output = Path(output)
    total_photos = sum(len(g) for g in groups)
    savings_bytes = 0

    rendered_groups = []
    for group in groups:
        scores = score_group(group)
        best = max(scores, key=scores.get)  # type: ignore[arg-type]
        items = []
        for p in group:
            is_best = (p == best)
            if not is_best:
                try:
                    savings_bytes += p.stat().st_size
                except OSError:
                    pass
            items.append({
                "name": p.name,
                "thumb_b64": _thumbnail_b64(p),
                "score": scores[p],
                "is_best": is_best,
            })
        rendered_groups.append({"paths": group, "items": items})

    html = TEMPLATE.render(
        groups=rendered_groups,
        total_groups=len(groups),
        total_photos=total_photos,
        savings_mb=f"{savings_bytes / 1024 / 1024:.1f}",
    )
    output.write_text(html, encoding="utf-8")
    return output
