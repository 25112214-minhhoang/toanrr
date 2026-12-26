"""Comprehensive unit tests for ZipLab v1.0 (zero external dependencies)."""

from __future__ import annotations

import ast
import hashlib
import struct
import tempfile
import unittest
import zlib
from pathlib import Path

from ziplab import (
    MODE_ARITHMETIC,
    MODE_HUFFMAN_ADAPTIVE,
    MODE_HUFFMAN_STATIC,
    MODE_LZ77_HUFFMAN,
    pack_directory_bytes,
    pack_zlab,
    unpack_directory_bytes,
    unpack_zlab,
)
from ziplab.core import (
    AdaptiveHuffmanFGK,
    MinHeap,
    analyze_entropy,
    crc32_ieee,
    encode_adaptive_huffman,
    encode_arithmetic,
    encode_lz77_huffman,
    encode_static_huffman,
)
from ziplab.datasets import generate_five_datasets

ALL_MODES = (
    MODE_HUFFMAN_STATIC,
    MODE_HUFFMAN_ADAPTIVE,
    MODE_LZ77_HUFFMAN,
    MODE_ARITHMETIC,
)


class TestZipLabCore(unittest.TestCase):
    def test_core_no_compression_library_imports(self) -> None:
        """R1: Verify core/ never imports zlib, gzip, lzma, or bz2."""
        forbidden = {"zlib", "gzip", "lzma", "bz2"}
        core_dir = Path(__file__).resolve().parents[1] / "src" / "ziplab" / "core"
        for py_file in core_dir.glob("*.py"):
            tree = ast.parse(py_file.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        self.assertNotIn(alias.name.split(".")[0], forbidden, f"{py_file.name} imports {alias.name}")
                elif isinstance(node, ast.ImportFrom) and node.module:
                    self.assertNotIn(node.module.split(".")[0], forbidden, f"{py_file.name} imports {node.module}")

    def test_crc32_matches_ieee_standard(self) -> None:
        samples = [b"", b"123456789", "Toán rời rạc — ZipLab v1.0".encode("utf-8"), bytes(range(256))]
        for s in samples:
            self.assertEqual(crc32_ieee(s), zlib.crc32(s) & 0xFFFFFFFF)

    def test_min_heap_ordering(self) -> None:
        values = [42, 7, 19, 3, 100, 7, 1, 55, 0, 12]
        heap: MinHeap[int] = MinHeap()
        for v in values:
            heap.push(v)
        popped = [heap.pop() for _ in range(len(values))]
        self.assertEqual(popped, sorted(values))

    def test_roundtrip_edge_cases_all_modes(self) -> None:
        cases = [
            ("empty.bin", b""),
            ("single.bin", b"A"),
            ("repeated.bin", b"Z" * 500),
            ("two_sym.bin", b"AB" * 200),
            ("skewed.bin", b"A" * 950 + b"B" * 50),
            ("vietnamese.txt", "Toán rời rạc là ngôn ngữ của máy tính! Mã Huffman & LZ77.".encode("utf-8") * 5),
            ("all_bytes.bin", bytes(range(256)) * 3),
        ]
        for name, raw in cases:
            for mode in ALL_MODES:
                with self.subTest(name=name, mode=mode):
                    zlab, crc, meta = pack_zlab(raw, mode=mode, filename=name)
                    self.assertEqual(crc, zlib.crc32(raw) & 0xFFFFFFFF)
                    archive = unpack_zlab(zlab)
                    self.assertEqual(archive.mode, mode)
                    self.assertEqual(archive.filename, name)
                    self.assertEqual(archive.orig_len, len(raw))
                    self.assertEqual(archive.data, raw)
                    if mode == MODE_HUFFMAN_ADAPTIVE:
                        self.assertTrue(meta["sibling_ok"])

    def test_roundtrip_five_n1_datasets(self) -> None:
        datasets = generate_five_datasets(seed=42)
        self.assertEqual(len(datasets), 5)
        for name, data in datasets:
            orig_sha = hashlib.sha256(data).hexdigest()
            rep = analyze_entropy(data)
            self.assertTrue(rep.shannon_bound_ok, f"Shannon bound failed for {name}")
            self.assertTrue(rep.kraft_ok, f"Kraft inequality failed for {name}")
            self.assertAlmostEqual(rep.kraft_sum, 1.0, places=9)
            for mode in ALL_MODES:
                with self.subTest(dataset=name, mode=mode):
                    zlab, _, _ = pack_zlab(data, mode=mode, filename=name)
                    restored = unpack_zlab(zlab).data
                    self.assertEqual(hashlib.sha256(restored).hexdigest(), orig_sha)

    def test_arithmetic_beats_huffman_on_skewed_distribution(self) -> None:
        """Extension proof: 95/5 distribution beats Huffman's 1 bit/symbol floor."""
        raw = b"A" * 1900 + b"B" * 100
        huff_payload, _ = encode_static_huffman(raw)
        arith_payload, _ = encode_arithmetic(raw)
        self.assertLess(len(arith_payload), len(huff_payload))

    def test_lz77_finds_matches_on_repetitive_input(self) -> None:
        raw = b"TOAN_ROI_RAC_HUFFMAN_LZ77_" * 50
        payload, meta = encode_lz77_huffman(raw)
        self.assertGreater(meta["match_count"], 0)
        self.assertLess(len(payload), len(raw) // 5)

    def test_fgk_sibling_property_invariant(self) -> None:
        data = b"abracadabra! abracadabra! mississippi river"
        _, meta = encode_adaptive_huffman(data, verify_invariant=True)
        self.assertTrue(meta["sibling_ok"])
        fgk = AdaptiveHuffmanFGK()
        self.assertTrue(fgk.verify_sibling_property())

    def test_crc32_tamper_detection(self) -> None:
        raw = b"Integrity verification test payload for ZipLab v1.0!"
        zlab, _, _ = pack_zlab(raw, MODE_HUFFMAN_STATIC, "integrity.txt")
        # Flip a byte in the CRC field
        tampered = bytearray(zlab)
        tampered[12] ^= 0xFF
        with self.assertRaisesRegex(ValueError, "CRC-32 mismatch"):
            unpack_zlab(bytes(tampered))

    def test_bad_magic_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "magic"):
            unpack_zlab(b"NOPE" + b"\x00" * 20)

    def test_directory_pack_unpack_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "src_dir"
            (src / "sub").mkdir(parents=True)
            (src / "a.txt").write_text("Xin chào ZipLab!", encoding="utf-8")
            (src / "sub" / "b.bin").write_bytes(bytes(range(64)) * 4)

            container = pack_directory_bytes(src)
            zlab, _, _ = pack_zlab(container, MODE_LZ77_HUFFMAN, "src_dir")
            restored_container = unpack_zlab(zlab).data

            dst = Path(tmp) / "out_dir"
            extracted = unpack_directory_bytes(restored_container, dst)
            self.assertEqual(len(extracted), 2)
            self.assertEqual((dst / "a.txt").read_text(encoding="utf-8"), "Xin chào ZipLab!")
            self.assertEqual((dst / "sub" / "b.bin").read_bytes(), bytes(range(64)) * 4)

    def test_directory_zip_slip_blocked(self) -> None:
        evil_rel = b"../escape.txt"
        evil_content = b"boom"
        container = b"ZDIR\x01" + struct.pack(">I", 1) + struct.pack(">HI", len(evil_rel), len(evil_content)) + evil_rel + evil_content
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "Unsafe path"):
                unpack_directory_bytes(container, Path(tmp) / "safe")


if __name__ == "__main__":
    unittest.main()
