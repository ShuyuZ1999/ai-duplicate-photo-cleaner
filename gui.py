#!/usr/bin/env python3
"""AI Duplicate Photo Cleaner — Minimal Tkinter GUI."""

from __future__ import annotations

import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from cleaner.scanner import scan_directory
from cleaner.hasher import compute_hashes, find_hash_candidates
from cleaner.comparator import refine_candidates
from cleaner.grouper import group_duplicates
from cleaner.quality import pick_best, score_group
from cleaner.reporter import generate_report


class App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("🖼️ AI Duplicate Photo Cleaner")
        self.geometry("720x520")
        self.configure(bg="#f0f0f0")

        # ── Top frame ──
        top = tk.Frame(self, bg="#f0f0f0")
        top.pack(fill="x", padx=16, pady=(16, 8))

        tk.Label(top, text="目标目录:", bg="#f0f0f0", font=("Arial", 13)).pack(side="left")
        self.dir_var = tk.StringVar()
        tk.Entry(top, textvariable=self.dir_var, width=42, font=("Arial", 12)).pack(side="left", padx=8)
        tk.Button(top, text="浏览…", command=self._browse, font=("Arial", 12)).pack(side="left")

        # ── Controls ──
        ctrl = tk.Frame(self, bg="#f0f0f0")
        ctrl.pack(fill="x", padx=16, pady=4)

        tk.Label(ctrl, text="相似度阈值:", bg="#f0f0f0").pack(side="left")
        self.threshold_var = tk.DoubleVar(value=0.92)
        tk.Spinbox(ctrl, from_=0.5, to=1.0, increment=0.01,
                   textvariable=self.threshold_var, width=6).pack(side="left", padx=4)

        tk.Button(ctrl, text="🔍 开始扫描", command=self._start_scan,
                  bg="#4CAF50", fg="white", font=("Arial", 13, "bold")).pack(side="left", padx=16)
        tk.Button(ctrl, text="📊 生成报告", command=self._gen_report,
                  font=("Arial", 12)).pack(side="left")

        # ── Progress ──
        self.progress = ttk.Progressbar(self, mode="indeterminate")
        self.progress.pack(fill="x", padx=16, pady=8)

        # ── Results ──
        self.text = tk.Text(self, wrap="word", font=("Menlo", 11), state="disabled")
        self.text.pack(fill="both", expand=True, padx=16, pady=(0, 16))

        self.groups: list[list[Path]] = []

    def _browse(self) -> None:
        d = filedialog.askdirectory()
        if d:
            self.dir_var.set(d)

    def _log(self, msg: str) -> None:
        self.text.configure(state="normal")
        self.text.insert("end", msg + "\n")
        self.text.see("end")
        self.text.configure(state="disabled")

    def _start_scan(self) -> None:
        d = self.dir_var.get().strip()
        if not d:
            messagebox.showwarning("提示", "请先选择目录！")
            return

        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        self.text.configure(state="disabled")
        self.progress.start()

        threading.Thread(target=self._run_scan, args=(d,), daemon=True).start()

    def _run_scan(self, directory: str) -> None:
        try:
            self._log(f"📂 扫描: {directory}")
            images = scan_directory(directory)
            self._log(f"   找到 {len(images)} 张图片")

            self._log("⏳ Stage 1 — 感知哈希...")
            hashes = compute_hashes(images)
            candidates = find_hash_candidates(hashes)
            self._log(f"   候选对: {len(candidates)}")

            if not candidates:
                self._log("✅ 没有发现重复照片！")
                self.progress.stop()
                return

            self._log("⏳ Stage 2 — 深度学习比对...")
            confirmed = refine_candidates(candidates, threshold=self.threshold_var.get())
            self._log(f"   确认重复对: {len(confirmed)}")

            self._log("⏳ Stage 3 — 分组...")
            self.groups = group_duplicates(confirmed)
            total = sum(len(g) - 1 for g in self.groups)
            self._log(f"🎯 发现 {len(self.groups)} 组重复，{total} 张可清理\n")

            for i, group in enumerate(self.groups, 1):
                scores = score_group(group)
                best = pick_best(group)
                self._log(f"── 第 {i} 组 ──")
                for p in group:
                    tag = " ✓ 保留" if p == best else " ✗ 删除"
                    self._log(f"  {p.name}  (质量: {scores[p]:.3f}){tag}")
                self._log("")

        except Exception as e:
            self._log(f"❌ 错误: {e}")
        finally:
            self.progress.stop()

    def _gen_report(self) -> None:
        if not self.groups:
            messagebox.showinfo("提示", "请先执行扫描！")
            return
        out = filedialog.asksaveasfilename(defaultextension=".html",
                                           filetypes=[("HTML", "*.html")])
        if out:
            generate_report(self.groups, output=out)
            messagebox.showinfo("完成", f"报告已生成: {out}")


if __name__ == "__main__":
    App().mainloop()
