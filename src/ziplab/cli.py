"""Command-line interface for ZipLab v1.0 (Topic 30)."""

from __future__ import annotations

import argparse
import hashlib
import sys
import time
from pathlib import Path

from .benchmark import format_markdown_table, run_benchmark, write_csv, write_tradeoff_svg
from .core import analyze_entropy, build_huffman_from_freq, format_symbol, render_tree_ascii
from .format import (
    MODE_LZ77_HUFFMAN,
    MODE_NAMES,
    is_directory_container,
    pack_directory_bytes,
    pack_zlab,
    unpack_directory_bytes,
    unpack_zlab,
)


def _cmd_compress(args: argparse.Namespace) -> int:
    src = Path(args.input)
    if not src.exists():
        print(f"Error: input path not found: {src}", file=sys.stderr)
        return 1

    if src.is_dir():
        raw = pack_directory_bytes(src)
        logical_name = src.name
    else:
        raw = src.read_bytes()
        logical_name = src.name

    out = Path(args.output) if args.output else src.with_name(src.name + ".zlab")
    t0 = time.perf_counter()
    zlab_bytes, checksum, meta = pack_zlab(raw, mode=args.mode, filename=logical_name)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    out.write_bytes(zlab_bytes)

    ratio = (len(zlab_bytes) / len(raw) * 100.0) if raw else 0.0
    print(f"[ZipLab v1.0] Compressed ({MODE_NAMES[args.mode]})")
    print(f"  Input     : {src} ({len(raw):,} bytes)")
    print(f"  Output    : {out} ({len(zlab_bytes):,} bytes, {ratio:.2f}%)")
    print(f"  CRC-32    : 0x{checksum:08X}")
    print(f"  Time      : {elapsed_ms:.2f} ms")
    if args.mode == 2 and "sibling_ok" in meta:
        print(f"  FGK Sibling Property: {'OK' if meta['sibling_ok'] else 'VIOLATED'}")
    if args.mode == 3 and "match_count" in meta:
        print(f"  LZ77 tokens: {meta['token_count']} ({meta['match_count']} matches)")
    return 0


def _cmd_decompress(args: argparse.Namespace) -> int:
    src = Path(args.input)
    if not src.exists():
        print(f"Error: archive not found: {src}", file=sys.stderr)
        return 1

    t0 = time.perf_counter()
    archive = unpack_zlab(src.read_bytes())
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    digest = hashlib.sha256(archive.data).hexdigest()

    if is_directory_container(archive.data):
        out_dir = Path(args.output) if args.output else Path(archive.filename)
        files = unpack_directory_bytes(archive.data, out_dir)
        print(f"[ZipLab v1.0] Extracted directory archive ({len(files)} files) -> {out_dir}")
    else:
        out_file = Path(args.output) if args.output else Path(archive.filename)
        out_file.parent.mkdir(parents=True, exist_ok=True)
        out_file.write_bytes(archive.data)
        print(f"[ZipLab v1.0] Decompressed -> {out_file} ({len(archive.data):,} bytes)")

    print(f"  Mode      : {MODE_NAMES[archive.mode]}")
    print(f"  CRC-32    : 0x{archive.checksum:08X} (VALID)")
    print(f"  SHA-256   : {digest}")
    print(f"  Time      : {elapsed_ms:.2f} ms")
    return 0


def _cmd_verify(args: argparse.Namespace) -> int:
    src = Path(args.input)
    archive = unpack_zlab(src.read_bytes())
    digest = hashlib.sha256(archive.data).hexdigest()
    print(f"VALID: {src} | mode={MODE_NAMES[archive.mode]} | orig={archive.orig_len} B | crc32=0x{archive.checksum:08X} | sha256={digest}")
    return 0


def _cmd_analyze(args: argparse.Namespace) -> int:
    data = Path(args.input).read_bytes()
    rep = analyze_entropy(data)
    print(f"[ZipLab v1.0] Entropy & Canonical Huffman Analysis: {args.input}")
    print(f"  Total bytes       : {rep.total_bytes:,}")
    print(f"  Alphabet |Sigma|  : {rep.alphabet_size}")
    print(f"  Entropy H         : {rep.entropy_h:.6f} bits/byte")
    print(f"  Avg length L      : {rep.avg_length_l:.6f} bits/byte")
    print(f"  Efficiency H / L  : {rep.efficiency * 100:.2f}%")
    print(f"  Shannon H<=L<H+1  : {'OK' if rep.shannon_bound_ok else 'FAIL'}")
    print(f"  Kraft sum         : {rep.kraft_sum:.8f} ({'OK' if rep.kraft_ok else 'FAIL'})")
    if args.tree and rep.frequencies:
        top = dict(sorted(rep.frequencies.items(), key=lambda kv: -kv[1])[: args.max_leaves])
        root, _, _ = build_huffman_from_freq(top)
        print("\nHuffman tree (top symbols by frequency):")
        print(render_tree_ascii(root))
    if args.table and rep.codes:
        print("\nCanonical codebook:")
        for sym, (code, length) in sorted(rep.codes.items(), key=lambda kv: (kv[1][1], kv[0]))[: args.max_leaves]:
            bin_code = format(code, f"0{length}b")
            print(f"  {format_symbol(sym):>8s} | freq={rep.frequencies[sym]:>6d} | len={length:>2d} | code={bin_code}")
    return 0


def _cmd_benchmark(args: argparse.Namespace) -> int:
    rows = run_benchmark(seed=args.seed)
    print(format_markdown_table(rows))
    if args.csv:
        write_csv(rows, args.csv)
        print(f"\nSaved CSV report -> {args.csv}")
    if args.svg:
        write_tradeoff_svg(rows, args.svg)
        print(f"Saved SVG chart  -> {args.svg}")
    if args.md:
        md_path = Path(args.md)
        md_path.parent.mkdir(parents=True, exist_ok=True)
        md_path.write_text(
            f"# Kết quả thực nghiệm ZipLab v1.0 (seed={args.seed})\n\n"
            + format_markdown_table(rows)
            + "\n",
            encoding="utf-8",
        )
        print(f"Saved MD report  -> {args.md}")
    all_ok = all(r.sha256_ok for r in rows)
    return 0 if all_ok else 1


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="ziplab", description="ZipLab v1.0 — Huffman, FGK, LZ77+Huffman & Arithmetic Coding")
    sub = p.add_subparsers(dest="command", required=True)

    pc = sub.add_parser("compress", help="Compress a file or directory to .zlab")
    pc.add_argument("input", help="Input file or directory")
    pc.add_argument("-o", "--output", help="Output .zlab path")
    pc.add_argument("-m", "--mode", type=int, default=MODE_LZ77_HUFFMAN, choices=[1, 2, 3, 4],
                    help="1=Static Huffman, 2=Adaptive FGK, 3=LZ77+Huffman, 4=Arithmetic")
    pc.set_defaults(func=_cmd_compress)

    pd = sub.add_parser("decompress", help="Decompress a .zlab archive and verify CRC-32")
    pd.add_argument("input", help="Input .zlab file")
    pd.add_argument("-o", "--output", help="Output file or directory path")
    pd.set_defaults(func=_cmd_decompress)

    pv = sub.add_parser("verify", help="Verify header and CRC-32 integrity of a .zlab file")
    pv.add_argument("input", help="Input .zlab file")
    pv.set_defaults(func=_cmd_verify)

    pa = sub.add_parser("analyze", help="Display Shannon entropy, Kraft sum, codebook, and ASCII Huffman tree")
    pa.add_argument("input", help="Input file")
    pa.add_argument("--tree", action="store_true", help="Print ASCII Huffman tree")
    pa.add_argument("--table", action="store_true", help="Print canonical codebook")
    pa.add_argument("--max-leaves", type=int, default=20, help="Max symbols to display")
    pa.set_defaults(func=_cmd_analyze)

    pb = sub.add_parser("benchmark", help="Run reproducible N1-N2 benchmark (seed=42) vs gzip and xz/lzma")
    pb.add_argument("--seed", type=int, default=42)
    pb.add_argument("--csv", help="Output CSV path")
    pb.add_argument("--svg", help="Output SVG tradeoff chart path")
    pb.add_argument("--md", help="Output Markdown table path")
    pb.set_defaults(func=_cmd_benchmark)

    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)
