"""LZ77 (32KB hash-chain sliding window) + Canonical Huffman coding (T4)."""

from __future__ import annotations

from typing import Dict, List, Tuple

from .bitio import BitReader, BitWriter
from .huffman import build_canonical_codes, build_decode_tree_from_canonical, build_huffman_from_freq

_WINDOW = 32768
_MIN_MATCH = 3
_MAX_MATCH = 258
_MAX_CHAIN = 64
_HASH_MASK = 0x7FFF


def _hash3(data: bytes, i: int) -> int:
    return ((data[i] << 10) ^ (data[i + 1] << 5) ^ data[i + 2]) & _HASH_MASK


def encode_lz77_huffman(data: bytes) -> Tuple[bytes, dict]:
    """Encode bytes with LZ77 hash-chain followed by Canonical Huffman."""
    n = len(data)
    if n == 0:
        return b"", {"token_count": 0, "match_count": 0}

    head = [-1] * 32768
    prev = [-1] * n
    tokens: List[Tuple[int, int]] = []  # (sym 0..255 literal | 256..511 match, dist)
    match_count = 0
    i = 0

    while i < n:
        best_len = 0
        best_dist = 0
        if i + _MIN_MATCH <= n:
            h = _hash3(data, i)
            pos = head[h]
            steps = 0
            while pos != -1 and (i - pos) <= _WINDOW and steps < _MAX_CHAIN:
                steps += 1
                length = 0
                max_l = min(_MAX_MATCH, n - i)
                while length < max_l and data[pos + length] == data[i + length]:
                    length += 1
                if length >= _MIN_MATCH and length > best_len:
                    best_len = length
                    best_dist = i - pos
                    if best_len == max_l:
                        break
                pos = prev[pos]

        if best_len >= _MIN_MATCH:
            tokens.append((256 + (best_len - _MIN_MATCH), best_dist))
            match_count += 1
            end = min(i + best_len, n - _MIN_MATCH + 1)
            for k in range(i, end):
                hk = _hash3(data, k)
                prev[k] = head[hk]
                head[hk] = k
            i += best_len
        else:
            tokens.append((data[i], 0))
            if i + _MIN_MATCH <= n:
                h = _hash3(data, i)
                prev[i] = head[h]
                head[h] = i
            i += 1

    freq: Dict[int, int] = {}
    for sym, _ in tokens:
        freq[sym] = freq.get(sym, 0) + 1

    _, lengths, codes = build_huffman_from_freq(freq)
    bw = BitWriter()
    bw.write_bits(len(lengths), 16)
    for sym, length in sorted(lengths.items(), key=lambda kv: kv[0]):
        bw.write_bits(sym, 16)
        bw.write_bits(length, 8)
    for sym, dist in tokens:
        code, length = codes[sym]
        bw.write_bits(code, length)
        if sym >= 256:
            bw.write_bits(dist - 1, 15)

    return bw.finish(), {"token_count": len(tokens), "match_count": match_count}


def decode_lz77_huffman(payload: bytes, orig_len: int) -> bytes:
    """Decode LZ77 + Canonical Huffman bitstream."""
    if orig_len == 0:
        return b""

    br = BitReader(payload)
    count = br.read_bits(16)
    lengths: Dict[int, int] = {}
    for _ in range(count):
        sym = br.read_bits(16)
        length = br.read_bits(8)
        lengths[sym] = length

    codes = build_canonical_codes(lengths)
    tree = build_decode_tree_from_canonical(codes)
    out = bytearray(orig_len)
    pos = 0

    while pos < orig_len:
        cur = tree
        while cur.sym == -1:
            nxt = cur.left if br.read_bit() == 0 else cur.right
            if nxt is None:
                raise ValueError("Corrupted LZ77+Huffman bitstream: invalid prefix path")
            cur = nxt
        if cur.sym < 256:
            out[pos] = cur.sym
            pos += 1
        else:
            length = cur.sym - 256 + _MIN_MATCH
            dist = br.read_bits(15) + 1
            if dist <= 0 or dist > pos or pos + length > orig_len:
                raise ValueError(f"Corrupted LZ77 back-reference: dist={dist}, len={length}, pos={pos}")
            for _ in range(length):
                out[pos] = out[pos - dist]
                pos += 1

    return bytes(out)
