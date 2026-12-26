"""Benchmark runner comparing all 4 ZipLab modes against reference gzip and xz/lzma (F4, N1, N2)."""

from __future__ import annotations

import csv
import gzip
import hashlib
import lzma
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

from .core import analyze_entropy
from .datasets import generate_five_datasets
from .format import (
    MODE_ARITHMETIC,
    MODE_HUFFMAN_ADAPTIVE,
    MODE_HUFFMAN_STATIC,
    MODE_LZ77_HUFFMAN,
    MODE_NAMES,
    pack_zlab,
    unpack_zlab,
)


@dataclass
class BenchRow:
    file: str
    orig_bytes: int
    algorithm: str
    comp_bytes: int
    ratio: float
    speed_mb_s: float
    time_ms: float
    entropy_h: float
    avg_len_l: str
    sha256_ok: bool


def run_benchmark(seed: int = 42) -> List[BenchRow]:
    """Run all 4 ZipLab modes + gzip + lzma(xz) across the 5 N1 datasets."""
    datasets = generate_five_datasets(seed=seed)
    rows: List[BenchRow] = []

    for name, data in datasets:
        report = analyze_entropy(data)
        orig_sha = hashlib.sha256(data).hexdigest()

        for mode in (MODE_HUFFMAN_STATIC, MODE_HUFFMAN_ADAPTIVE, MODE_LZ77_HUFFMAN, MODE_ARITHMETIC):
            t0 = time.perf_counter()
            zlab_bytes, _, _ = pack_zlab(data, mode=mode, filename=name)
            ms = max(0.05, (time.perf_counter() - t0) * 1000.0)
            restored = unpack_zlab(zlab_bytes).data
            ok = hashlib.sha256(restored).hexdigest() == orig_sha
            ratio = len(zlab_bytes) / max(1, len(data))
            speed = (len(data) / (1024.0 * 1024.0)) / (ms / 1000.0)
            rows.append(
                BenchRow(
                    file=name,
                    orig_bytes=len(data),
                    algorithm=MODE_NAMES[mode],
                    comp_bytes=len(zlab_bytes),
                    ratio=ratio,
                    speed_mb_s=speed,
                    time_ms=ms,
                    entropy_h=report.entropy_h,
                    avg_len_l=f"{report.avg_length_l:.4f}" if mode == MODE_HUFFMAN_STATIC else "—",
                    sha256_ok=ok,
                )
            )

        # Reference gzip (RFC 1952)
        t0 = time.perf_counter()
        gz = gzip.compress(data, compresslevel=6, mtime=0)
        ms = max(0.05, (time.perf_counter() - t0) * 1000.0)
        ok = hashlib.sha256(gzip.decompress(gz)).hexdigest() == orig_sha
        rows.append(
            BenchRow(
                file=name,
                orig_bytes=len(data),
                algorithm="gzip (đối chứng)",
                comp_bytes=len(gz),
                ratio=len(gz) / max(1, len(data)),
                speed_mb_s=(len(data) / (1024.0 * 1024.0)) / (ms / 1000.0),
                time_ms=ms,
                entropy_h=report.entropy_h,
                avg_len_l="—",
                sha256_ok=ok,
            )
        )

        # Reference xz / LZMA
        t0 = time.perf_counter()
        xz = lzma.compress(data, format=lzma.FORMAT_XZ, preset=6)
        ms = max(0.05, (time.perf_counter() - t0) * 1000.0)
        ok = hashlib.sha256(lzma.decompress(xz)).hexdigest() == orig_sha
        rows.append(
            BenchRow(
                file=name,
                orig_bytes=len(data),
                algorithm="xz/lzma (đối chứng)",
                comp_bytes=len(xz),
                ratio=len(xz) / max(1, len(data)),
                speed_mb_s=(len(data) / (1024.0 * 1024.0)) / (ms / 1000.0),
                time_ms=ms,
                entropy_h=report.entropy_h,
                avg_len_l="—",
                sha256_ok=ok,
            )
        )

    return rows


def write_csv(rows: List[BenchRow], out_path: str | Path) -> None:
    p = Path(out_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["file", "orig_bytes", "algorithm", "comp_bytes", "ratio", "speed_MB_s", "time_ms", "H_bits", "L_bits", "sha256_ok"])
        for r in rows:
            w.writerow([
                r.file,
                r.orig_bytes,
                r.algorithm,
                r.comp_bytes,
                f"{r.ratio:.4f}",
                f"{r.speed_mb_s:.3f}",
                f"{r.time_ms:.2f}",
                f"{r.entropy_h:.4f}",
                r.avg_len_l,
                r.sha256_ok,
            ])


def write_tradeoff_svg(rows: List[BenchRow], out_path: str | Path) -> None:
    """Write a clean standalone SVG compression-ratio vs. time tradeoff chart (N2)."""
    by_algo: Dict[str, List[BenchRow]] = {}
    for r in rows:
        by_algo.setdefault(r.algorithm, []).append(r)

    pts = [
        (
            algo,
            sum(x.time_ms for x in vals) / len(vals),
            (sum(x.ratio for x in vals) / len(vals)) * 100.0,
        )
        for algo, vals in by_algo.items()
    ]
    w, h = 880, 380
    pad_l, pad_r, pad_t, pad_b = 75, 250, 46, 56
    plot_w = w - pad_l - pad_r
    plot_h = h - pad_t - pad_b
    max_ms = max(p[1] for p in pts) * 1.18
    max_ratio = 115.0
    colors = ["#38bdf8", "#f59e0b", "#22c55e", "#a78bfa", "#f43f5e", "#14b8a6"]

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        '<rect width="100%" height="100%" fill="#0f172a" rx="12"/>',
        '<text x="28" y="28" fill="#e2e8f0" font-family="system-ui,sans-serif" font-size="15" font-weight="700">ZipLab v1.0 — Đánh đổi Tỷ lệ nén vs. Thời gian nén (Trung bình 5 tệp N1, seed=42)</text>',
        f'<line x1="{pad_l}" y1="{pad_t}" x2="{pad_l}" y2="{pad_t + plot_h}" stroke="#475569" stroke-width="1.5"/>',
        f'<line x1="{pad_l}" y1="{pad_t + plot_h}" x2="{pad_l + plot_w}" y2="{pad_t + plot_h}" stroke="#475569" stroke-width="1.5"/>',
        f'<text x="{pad_l + plot_w / 2}" y="{h - 14}" text-anchor="middle" fill="#94a3b8" font-family="system-ui,sans-serif" font-size="12">Thời gian nén trung bình (ms) — càng nhỏ càng nhanh</text>',
        f'<text x="18" y="{pad_t + plot_h / 2}" text-anchor="middle" transform="rotate(-90 18 {pad_t + plot_h / 2})" fill="#94a3b8" font-family="system-ui,sans-serif" font-size="12">Kích thước sau nén (%)</text>',
    ]
    for yv in (0, 25, 50, 75, 100):
        y = pad_t + plot_h - (yv / max_ratio) * plot_h
        svg.append(f'<line x1="{pad_l}" y1="{y:.1f}" x2="{pad_l + plot_w}" y2="{y:.1f}" stroke="#1e293b" stroke-width="1"/>')
        svg.append(f'<text x="{pad_l - 10}" y="{y + 4:.1f}" text-anchor="end" fill="#94a3b8" font-family="monospace" font-size="11">{yv}%</text>')

    for idx, (algo, ms, ratio_pct) in enumerate(pts):
        col = colors[idx % len(colors)]
        x = pad_l + (ms / max_ms) * plot_w
        y = pad_t + plot_h - (ratio_pct / max_ratio) * plot_h
        svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7.5" fill="{col}" stroke="#0f172a" stroke-width="1.5"/>')
        svg.append(f'<text x="{x + 11:.1f}" y="{y + 4:.1f}" fill="#e2e8f0" font-family="monospace" font-size="10.5">{ratio_pct:.1f}% ({ms:.1f}ms)</text>')
        ly = pad_t + 20 + idx * 28
        lx = pad_l + plot_w + 22
        svg.append(f'<rect x="{lx}" y="{ly - 10}" width="12" height="12" rx="2" fill="{col}"/>')
        svg.append(f'<text x="{lx + 18}" y="{ly}" fill="#e2e8f0" font-family="system-ui,sans-serif" font-size="12">{algo}</text>')

    svg.append("</svg>")
    p = Path(out_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\n".join(svg), encoding="utf-8")


def format_markdown_table(rows: List[BenchRow]) -> str:
    lines = [
        "| Tệp (Gốc) | Thuật toán | Nén (B) | Tỷ lệ | Tốc độ (MB/s) | Thời gian (ms) | H / L (bit) | SHA-256 |",
        "| :--- | :--- | ---: | ---: | ---: | ---: | :---: | :---: |",
    ]
    for r in rows:
        hl = f"{r.entropy_h:.2f} / {r.avg_len_l}"
        ok = "OK" if r.sha256_ok else "FAIL"
        lines.append(
            f"| `{r.file}` ({r.orig_bytes / 1024:.1f} KB) | {r.algorithm} | {r.comp_bytes:,} | "
            f"{r.ratio * 100:.1f}% | {r.speed_mb_s:.2f} | {r.time_ms:.2f} | {hl} | {ok} |"
        )
    return "\n".join(lines)
