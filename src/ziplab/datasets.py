"""Deterministic 5-file dataset generator (N1, R4 — seed=42 Mulberry32 matching ziplab.html)."""

from __future__ import annotations

import struct
from typing import Callable, List, Tuple


def make_mulberry32(seed: int = 42) -> Callable[[], float]:
    """Exact 32-bit Mulberry32 PRNG matching the JavaScript implementation."""
    state = [seed & 0xFFFFFFFF]

    def _next() -> float:
        state[0] = (state[0] + 0x6D2B79F5) & 0xFFFFFFFF
        t = state[0]
        t = ((t ^ (t >> 15)) * (1 | t)) & 0xFFFFFFFF
        t = (t ^ (t + (((t ^ (t >> 7)) * (61 | t)) & 0xFFFFFFFF))) & 0xFFFFFFFF
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296.0

    return _next


def generate_five_datasets(seed: int = 42) -> List[Tuple[str, bytes]]:
    """Generate the 5 standard N1 benchmark files deterministically."""
    rng = make_mulberry32(seed)

    # 1. Vietnamese text
    vn_sentence = (
        "Toán rời rạc nghiên cứu logic, tập hợp, quan hệ, tổ hợp, đồ thị và cây. "
        "Thuật toán Huffman tìm mã tiền tố tối ưu với độ phức tạp O(|Σ|log|Σ|). "
        "Thuật toán LZ77 khai thác chuỗi lặp trong cửa sổ trượt. "
    )
    vn = (vn_sentence * 90).encode("utf-8")

    # 2. Source code
    code_block = (
        "function compress(buf, win=32768) {\n"
        "  let out = [], i = 0;\n"
        "  while (i < buf.length) { out.push(buf[i++]); }\n"
        "  return out;\n"
        "}\n"
    )
    code = (code_block * 140).encode("utf-8")

    # 3. Structured CSV
    rows = ["id,province,score,grade,status"]
    provinces = ["HaNoi", "DaNang", "TPHCM", "HaiPhong", "CanTho"]
    for i in range(1, 501):
        score = 6.0 + rng() * 4.0
        grade = "A" if i % 3 == 0 else "B"
        rows.append(f"{i},{provinces[i % 5]},{score:.2f},{grade},ACTIVE")
    csv_data = "\n".join(rows).encode("utf-8")

    # 4. Synthetic 24-bit 80x80 BMP with flat color bands
    w, h = 80, 80
    pix = w * h * 3
    bmp = bytearray(54 + pix)
    bmp[0:2] = b"BM"
    struct.pack_into("<I", bmp, 2, 54 + pix)
    struct.pack_into("<I", bmp, 10, 54)
    struct.pack_into("<I", bmp, 14, 40)
    struct.pack_into("<i", bmp, 18, w)
    struct.pack_into("<i", bmp, 22, h)
    struct.pack_into("<H", bmp, 26, 1)
    struct.pack_into("<H", bmp, 28, 24)
    for y in range(h):
        band = (y // 16) * 40
        for x in range(w):
            idx = 54 + (y * w + x) * 3
            bmp[idx] = band & 0xFF
            bmp[idx + 1] = ((x // 16) * 50) & 0xFF
            bmp[idx + 2] = 180

    # 5. Pseudo-random bytes (entropy ~8 bits/byte, simulating already-compressed data)
    rand_bytes = bytes(int(rng() * 256) & 0xFF for _ in range(16384))

    return [
        ("1_vanban_VN.txt", vn),
        ("2_manguon.js", code),
        ("3_dulieu.csv", csv_data),
        ("4_anh_mau.bmp", bytes(bmp)),
        ("5_danen_random.bin", rand_bytes),
    ]
