"""Binary .zlab container format (byte-for-byte compatible with ziplab.html) plus directory archive helper."""

from __future__ import annotations

import os
import struct
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple

from .core import (
    crc32_ieee,
    decode_adaptive_huffman,
    decode_arithmetic,
    decode_lz77_huffman,
    decode_static_huffman,
    encode_adaptive_huffman,
    encode_arithmetic,
    encode_lz77_huffman,
    encode_static_huffman,
)

ZLAB_MAGIC = b"ZLAB"
ZLAB_VERSION = 1
ZDIR_MAGIC = b"ZDIR\x01"

MODE_HUFFMAN_STATIC = 1
MODE_HUFFMAN_ADAPTIVE = 2
MODE_LZ77_HUFFMAN = 3
MODE_ARITHMETIC = 4

MODE_NAMES: Dict[int, str] = {
    MODE_HUFFMAN_STATIC: "Huffman tĩnh (Canonical)",
    MODE_HUFFMAN_ADAPTIVE: "Huffman thích nghi (FGK)",
    MODE_LZ77_HUFFMAN: "LZ77 + Huffman",
    MODE_ARITHMETIC: "Mã số học 30-bit (Mở rộng)",
}


@dataclass
class ZlabArchive:
    version: int
    mode: int
    filename: str
    orig_len: int
    checksum: int
    data: bytes


def pack_zlab(data: bytes, mode: int = MODE_LZ77_HUFFMAN, filename: str = "data.bin") -> Tuple[bytes, int, dict]:
    """Pack raw bytes into a .zlab archive: ZLAB(4)|ver(1)|mode(1)|nameLen(2)|origLen(4)|crc32(4)|name|payload."""
    if mode == MODE_HUFFMAN_STATIC:
        payload, meta = encode_static_huffman(data)
    elif mode == MODE_HUFFMAN_ADAPTIVE:
        payload, meta = encode_adaptive_huffman(data)
    elif mode == MODE_LZ77_HUFFMAN:
        payload, meta = encode_lz77_huffman(data)
    elif mode == MODE_ARITHMETIC:
        payload, meta = encode_arithmetic(data)
    else:
        raise ValueError(f"Unsupported compression mode: {mode}")

    name_bytes = filename.encode("utf-8")
    if len(name_bytes) > 65535:
        raise ValueError("Filename exceeds maximum UTF-8 length (65535 bytes)")

    checksum = crc32_ieee(data)
    header = struct.pack(">4sBBHII", ZLAB_MAGIC, ZLAB_VERSION, mode, len(name_bytes), len(data), checksum)
    return header + name_bytes + payload, checksum, meta


def unpack_zlab(zlab_bytes: bytes) -> ZlabArchive:
    """Unpack a .zlab archive and verify its IEEE 802.3 CRC-32 checksum."""
    if len(zlab_bytes) < 16:
        raise ValueError("Invalid .zlab file: shorter than 16-byte header")

    magic, version, mode, name_len, orig_len, expected_crc = struct.unpack(">4sBBHII", zlab_bytes[:16])
    if magic != ZLAB_MAGIC:
        raise ValueError("Invalid .zlab file: bad magic header (expected ZLAB)")
    if version != ZLAB_VERSION:
        raise ValueError(f"Unsupported .zlab version: {version}")
    if len(zlab_bytes) < 16 + name_len:
        raise ValueError("Invalid .zlab file: truncated filename in header")

    filename = zlab_bytes[16 : 16 + name_len].decode("utf-8")
    payload = zlab_bytes[16 + name_len :]

    if mode == MODE_HUFFMAN_STATIC:
        data = decode_static_huffman(payload, orig_len)
    elif mode == MODE_HUFFMAN_ADAPTIVE:
        data = decode_adaptive_huffman(payload, orig_len)
    elif mode == MODE_LZ77_HUFFMAN:
        data = decode_lz77_huffman(payload, orig_len)
    elif mode == MODE_ARITHMETIC:
        data = decode_arithmetic(payload, orig_len)
    else:
        raise ValueError(f"Unsupported compression mode in header: {mode}")

    actual_crc = crc32_ieee(data)
    if actual_crc != expected_crc:
        raise ValueError(f"CRC-32 mismatch! expected=0x{expected_crc:08X}, actual=0x{actual_crc:08X}")

    return ZlabArchive(
        version=version,
        mode=mode,
        filename=filename,
        orig_len=orig_len,
        checksum=actual_crc,
        data=data,
    )


def pack_directory_bytes(root_dir: str | Path) -> bytes:
    """Serialize a directory tree deterministically into a ZDIR container."""
    root = Path(root_dir).resolve()
    files: List[Path] = sorted(p for p in root.rglob("*") if p.is_file())
    buf = bytearray(ZDIR_MAGIC)
    buf.extend(struct.pack(">I", len(files)))
    for fpath in files:
        rel = fpath.relative_to(root).as_posix().encode("utf-8")
        content = fpath.read_bytes()
        buf.extend(struct.pack(">HI", len(rel), len(content)))
        buf.extend(rel)
        buf.extend(content)
    return bytes(buf)


def is_directory_container(data: bytes) -> bool:
    return data.startswith(ZDIR_MAGIC)


def unpack_directory_bytes(container: bytes, out_dir: str | Path) -> List[Path]:
    """Extract a ZDIR container safely into out_dir (blocking path traversal)."""
    if not is_directory_container(container):
        raise ValueError("Not a valid ZDIR directory container")
    offset = len(ZDIR_MAGIC)
    (file_count,) = struct.unpack(">I", container[offset : offset + 4])
    offset += 4
    root = Path(out_dir).resolve()
    root.mkdir(parents=True, exist_ok=True)
    extracted: List[Path] = []
    for _ in range(file_count):
        rel_len, content_len = struct.unpack(">HI", container[offset : offset + 6])
        offset += 6
        rel = container[offset : offset + rel_len].decode("utf-8")
        offset += rel_len
        content = container[offset : offset + content_len]
        offset += content_len
        # Guard against zip-slip / absolute paths
        target = (root / os.path.normpath(rel)).resolve()
        if not str(target).startswith(str(root) + os.sep) and target != root:
            raise ValueError(f"Unsafe path in archive rejected: {rel}")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
        extracted.append(target)
    return extracted
