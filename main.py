#!/usr/bin/env python3
"""AI Duplicate Photo Cleaner — CLI entry point."""

from __future__ import annotations

import sys
from pathlib import Path

import click
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from rich.table import Table
from send2trash import send2trash

from cleaner.scanner import scan_directory
from cleaner.hasher import compute_hashes, find_hash_candidates
from cleaner.comparator import refine_candidates
from cleaner.grouper import group_duplicates
from cleaner.quality import score_group, pick_best
from cleaner.reporter import generate_report

console = Console()


@click.group()
@click.version_option("1.0.0")
def cli():
    """🖼️  AI Duplicate Photo Cleaner — 智能重复照片清理工具"""
    pass


@cli.command()
@click.argument("directory", type=click.Path(exists=True))
@click.option("--threshold", "-t", default=0.92, show_default=True,
              help="Deep-learning similarity threshold (0-1).")
@click.option("--hash-distance", "-d", default=12, show_default=True,
              help="Max pHash Hamming distance for Stage-1 candidates.")
@click.option("--report", "-r", is_flag=True, help="Generate an HTML visual report.")
@click.option("--report-path", default="report.html", show_default=True,
              help="Output path for the HTML report.")
@click.option("--clean", "-c", is_flag=True, help="Move duplicates to trash (keeps best).")
@click.option("--dry-run", is_flag=True, help="Show what would be deleted without actually deleting.")
@click.option("--no-recursive", is_flag=True, help="Do not recurse into subdirectories.")
def scan(directory: str, threshold: float, hash_distance: int,
         report: bool, report_path: str, clean: bool, dry_run: bool, no_recursive: bool):
    """Scan DIRECTORY for duplicate photos."""

    console.print(f"\n[bold cyan]🖼️  AI Duplicate Photo Cleaner[/bold cyan]\n")

    # ── Stage 0: Scan ──────────────────────────────────────────────
    with console.status("[bold green]扫描图片文件..."):
        images = scan_directory(directory, recursive=not no_recursive)

    if not images:
        console.print("[yellow]⚠  未找到图片文件。[/yellow]")
        return

    console.print(f"  📂 找到 [bold]{len(images)}[/bold] 张图片\n")

    # ── Stage 1: Perceptual hashing ────────────────────────────────
    console.print("[bold]Stage 1/3 — 感知哈希 (pHash) 快速筛选...[/bold]")
    with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"),
                  BarColumn(), TaskProgressColumn(), console=console) as progress:
        task = progress.add_task("计算哈希", total=len(images))
        hashes = {}
        for p in images:
            from cleaner.hasher import compute_phash
            h = compute_phash(p)
            if h is not None:
                hashes[p] = h
            progress.advance(task)

    candidates = find_hash_candidates(hashes, max_distance=hash_distance)
    console.print(f"  🔍 Stage 1 候选重复对: [bold]{len(candidates)}[/bold]\n")

    if not candidates:
        console.print("[green]✅ 未发现重复照片！你的相册很干净！[/green]")
        return

    # ── Stage 2: Deep learning refinement ──────────────────────────
    console.print("[bold]Stage 2/3 — 深度学习 (ResNet50) 精确比对...[/bold]")
    with console.status("[bold green]提取深度特征..."):
        confirmed = refine_candidates(candidates, threshold=threshold)

    console.print(f"  🧠 确认重复对: [bold]{len(confirmed)}[/bold]\n")

    if not confirmed:
        console.print("[green]✅ 经深度学习验证，没有真正的重复照片！[/green]")
        return

    # ── Stage 3: Grouping ──────────────────────────────────────────
    console.print("[bold]Stage 3/3 — 智能分组 & 质量评分...[/bold]")
    groups = group_duplicates(confirmed)
    total_dupes = sum(len(g) - 1 for g in groups)

    console.print(f"  📊 发现 [bold red]{len(groups)}[/bold red] 组重复，"
                  f"共 [bold red]{total_dupes}[/bold red] 张可清理\n")

    # ── Display results ────────────────────────────────────────────
    for i, group in enumerate(groups, 1):
        scores = score_group(group)
        best = pick_best(group)

        table = Table(title=f"第 {i} 组", show_lines=True)
        table.add_column("文件", style="cyan")
        table.add_column("质量分", justify="right")
        table.add_column("状态", justify="center")

        for p in group:
            status = "[bold green]✓ 保留[/bold green]" if p == best else "[red]✗ 删除[/red]"
            table.add_row(str(p.name), f"{scores[p]:.3f}", status)

        console.print(table)
        console.print()

    # ── Report ─────────────────────────────────────────────────────
    if report:
        rp = generate_report(groups, output=report_path)
        console.print(f"[bold green]📊 报告已生成: {rp}[/bold green]\n")

    # ── Clean ──────────────────────────────────────────────────────
    if clean:
        to_remove: list[Path] = []
        for group in groups:
            best = pick_best(group)
            for p in group:
                if p != best:
                    to_remove.append(p)

        if dry_run:
            console.print("[yellow]🏃 Dry-run 模式 — 以下文件将被清理（实际未删除）:[/yellow]")
            for p in to_remove:
                console.print(f"  🗑️  {p}")
        else:
            for p in to_remove:
                try:
                    send2trash(str(p))
                    console.print(f"  🗑️  已移至回收站: {p.name}")
                except Exception as e:
                    console.print(f"  [red]❌ 无法删除 {p.name}: {e}[/red]")

        saved_mb = sum(p.stat().st_size for p in to_remove if p.exists()) / 1024 / 1024
        console.print(f"\n[bold green]🎉 共清理 {len(to_remove)} 张重复照片"
                      f"{'（dry-run）' if dry_run else ''}，"
                      f"释放约 {saved_mb:.1f} MB 空间！[/bold green]")


if __name__ == "__main__":
    cli()
