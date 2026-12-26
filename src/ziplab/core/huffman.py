"""Static Canonical Huffman coding, entropy analysis, Kraft check, and tree rendering (T1-T3)."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from .bitio import BitReader, BitWriter
from .heap import MinHeap


@dataclass
class HuffmanNode:
    symbol: int  # -1 for internal node
    freq: int
    uid: int
    left: Optional["HuffmanNode"] = None
    right: Optional["HuffmanNode"] = None

    @property
    def is_leaf(self) -> bool:
        return self.left is None and self.right is None


@dataclass
class EntropyReport:
    total_bytes: int
    alphabet_size: int
    entropy_h: float
    avg_length_l: float
    kraft_sum: float
    efficiency: float
    shannon_bound_ok: bool
    kraft_ok: bool
    frequencies: Dict[int, int]
    lengths: Dict[int, int]
    codes: Dict[int, Tuple[int, int]]  # sym -> (code, bit_len)


def build_canonical_codes(lengths: Dict[int, int]) -> Dict[int, Tuple[int, int]]:
    """Assign deterministic canonical prefix codes sorted by (length, symbol)."""
    items = sorted(lengths.items(), key=lambda kv: (kv[1], kv[0]))
    codes: Dict[int, Tuple[int, int]] = {}
    code = 0
    prev_len = 0
    for sym, length in items:
        code <<= (length - prev_len)
        codes[sym] = (code, length)
        code += 1
        prev_len = length
    return codes


def build_huffman_from_freq(
    freq: Dict[int, int],
) -> Tuple[Optional[HuffmanNode], Dict[int, int], Dict[int, Tuple[int, int]]]:
    """Build Huffman tree using our MinHeap in O(|Sigma| log |Sigma|) time."""
    entries = [(sym, f) for sym, f in freq.items() if f > 0]
    if not entries:
        return None, {}, {}
    if len(entries) == 1:
        sym, f = entries[0]
        root = HuffmanNode(symbol=sym, freq=f, uid=0)
        lengths = {sym: 1}
        return root, lengths, {sym: (0, 1)}

    uid = 0
    heap: MinHeap[HuffmanNode] = MinHeap(key=lambda n: (n.freq, n.uid))
    for sym, f in entries:
        heap.push(HuffmanNode(symbol=sym, freq=f, uid=uid))
        uid += 1

    while len(heap) > 1:
        a = heap.pop()
        b = heap.pop()
        heap.push(HuffmanNode(symbol=-1, freq=a.freq + b.freq, uid=uid, left=a, right=b))
        uid += 1

    root = heap.pop()
    lengths: Dict[int, int] = {}

    def _walk(node: HuffmanNode, depth: int) -> None:
        if node.is_leaf:
            lengths[node.symbol] = depth
            return
        if node.left is not None:
            _walk(node.left, depth + 1)
        if node.right is not None:
            _walk(node.right, depth + 1)

    _walk(root, 0)
    return root, lengths, build_canonical_codes(lengths)


class _DecodeNode:
    __slots__ = ("left", "right", "sym")

    def __init__(self) -> None:
        self.left: Optional[_DecodeNode] = None
        self.right: Optional[_DecodeNode] = None
        self.sym = -1


def build_decode_tree_from_canonical(codes: Dict[int, Tuple[int, int]]) -> _DecodeNode:
    root = _DecodeNode()
    for sym, (code, length) in codes.items():
        cur = root
        for i in range(length - 1, -1, -1):
            bit = (code >> i) & 1
            if bit == 0:
                if cur.left is None:
                    cur.left = _DecodeNode()
                cur = cur.left
            else:
                if cur.right is None:
                    cur.right = _DecodeNode()
                cur = cur.right
        cur.sym = sym
    return root


def encode_static_huffman(data: bytes) -> Tuple[bytes, dict]:
    """Encode bytes using Canonical Static Huffman. Matches ziplab.html bitstream."""
    if not data:
        return b"", {"root": None, "freq": {}, "lengths": {}, "codes": {}}

    freq: Dict[int, int] = {}
    for b in data:
        freq[b] = freq.get(b, 0) + 1

    root, lengths, codes = build_huffman_from_freq(freq)
    bw = BitWriter()
    bw.write_bits(len(lengths), 16)
    for sym, length in sorted(lengths.items(), key=lambda kv: kv[0]):
        bw.write_bits(sym, 8)
        bw.write_bits(length, 8)
    for b in data:
        code, length = codes[b]
        bw.write_bits(code, length)

    return bw.finish(), {
        "root": root,
        "freq": freq,
        "lengths": lengths,
        "codes": codes,
    }


def decode_static_huffman(payload: bytes, orig_len: int) -> bytes:
    """Decode Canonical Static Huffman bitstream."""
    if orig_len == 0:
        return b""

    br = BitReader(payload)
    count = br.read_bits(16)
    lengths: Dict[int, int] = {}
    for _ in range(count):
        sym = br.read_bits(8)
        length = br.read_bits(8)
        lengths[sym] = length

    codes = build_canonical_codes(lengths)
    tree = build_decode_tree_from_canonical(codes)
    out = bytearray(orig_len)
    for i in range(orig_len):
        cur = tree
        while cur.sym == -1:
            bit = br.read_bit()
            nxt = cur.left if bit == 0 else cur.right
            if nxt is None:
                raise ValueError("Corrupted Huffman bitstream: invalid prefix code path")
            cur = nxt
        out[i] = cur.sym
    return bytes(out)


def analyze_entropy(data: bytes) -> EntropyReport:
    """Compute Shannon entropy H, avg Huffman length L, Kraft sum, and bounds."""
    n = len(data)
    if n == 0:
        return EntropyReport(
            total_bytes=0,
            alphabet_size=0,
            entropy_h=0.0,
            avg_length_l=0.0,
            kraft_sum=0.0,
            efficiency=1.0,
            shannon_bound_ok=True,
            kraft_ok=True,
            frequencies={},
            lengths={},
            codes={},
        )

    freq: Dict[int, int] = {}
    for b in data:
        freq[b] = freq.get(b, 0) + 1

    _, lengths, codes = build_huffman_from_freq(freq)
    h = 0.0
    avg_l = 0.0
    kraft = 0.0
    for sym, f in freq.items():
        p = f / n
        h -= p * math.log2(p)
        length = lengths[sym]
        avg_l += p * length
        kraft += 2.0 ** (-length)

    shannon_ok = (avg_l + 1e-9 >= h) and (avg_l < h + 1.0 + 1e-9)
    kraft_ok = kraft <= 1.0 + 1e-9
    efficiency = (h / avg_l) if avg_l > 0 else 1.0
    return EntropyReport(
        total_bytes=n,
        alphabet_size=len(freq),
        entropy_h=h,
        avg_length_l=avg_l,
        kraft_sum=kraft,
        efficiency=efficiency,
        shannon_bound_ok=shannon_ok,
        kraft_ok=kraft_ok,
        frequencies=freq,
        lengths=lengths,
        codes=codes,
    )


def format_symbol(sym: int) -> str:
    if sym == 32:
        return "SPACE"
    if sym == 10:
        return "\\n"
    if sym == 13:
        return "\\r"
    if sym == 9:
        return "\\t"
    if 33 <= sym <= 126:
        return repr(chr(sym))
    return f"0x{sym:02X}"


def render_tree_ascii(root: Optional[HuffmanNode], max_leaves: int = 24) -> str:
    """Render a compact ASCII Huffman tree for terminal inspection."""
    if root is None:
        return "(empty tree)"

    lines: List[str] = []

    def _draw(node: HuffmanNode, prefix: str, edge: str, is_last: bool) -> None:
        connector = "└── " if is_last else "├── "
        if node.is_leaf:
            label = f"{format_symbol(node.symbol)} (freq={node.freq})"
        else:
            label = f"[{node.freq}]"
        tag = f"{edge}: " if edge else ""
        lines.append(f"{prefix}{connector}{tag}{label}")
        child_prefix = prefix + ("    " if is_last else "│   ")
        children: List[Tuple[str, HuffmanNode]] = []
        if node.left is not None:
            children.append(("0", node.left))
        if node.right is not None:
            children.append(("1", node.right))
        for idx, (bit, child) in enumerate(children):
            _draw(child, child_prefix, bit, idx == len(children) - 1)

    _draw(root, "", "", True)
    return "\n".join(lines)
