"""Adaptive Huffman (FGK - Faller-Gallager-Knuth) with Sibling Property verification (T4)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Tuple

from .bitio import BitReader, BitWriter

_NYT = -2
_INTERNAL = -1


@dataclass
class _FGKNode:
    order: int
    weight: int
    sym: int
    parent: Optional["_FGKNode"] = None
    left: Optional["_FGKNode"] = None
    right: Optional["_FGKNode"] = None


class AdaptiveHuffmanFGK:
    """FGK tree maintaining the Gallager sibling property invariant."""

    MAX_ORDER = 512

    def __init__(self) -> None:
        self.order_list: List[Optional[_FGKNode]] = [None] * (self.MAX_ORDER + 1)
        self.sym_node: List[Optional[_FGKNode]] = [None] * 256
        self.root = _FGKNode(order=self.MAX_ORDER, weight=0, sym=_NYT)
        self.nyt = self.root
        self.order_list[self.MAX_ORDER] = self.root
        self.min_order = self.MAX_ORDER

    def get_code_bits(self, node: _FGKNode) -> List[int]:
        bits: List[int] = []
        cur = node
        while cur.parent is not None:
            bits.append(0 if cur is cur.parent.left else 1)
            cur = cur.parent
        bits.reverse()
        return bits

    def swap_nodes(self, a: _FGKNode, b: _FGKNode) -> None:
        pa, pb = a.parent, b.parent
        if pa is None or pb is None:
            return
        a_is_left = pa.left is a
        b_is_left = pb.left is b
        if a_is_left:
            pa.left = b
        else:
            pa.right = b
        if b_is_left:
            pb.left = a
        else:
            pb.right = a
        a.parent, b.parent = pb, pa
        a.order, b.order = b.order, a.order
        self.order_list[a.order] = a
        self.order_list[b.order] = b

    def update(self, node: _FGKNode) -> None:
        cur: Optional[_FGKNode] = node
        while cur is not None:
            leader = cur
            for order in range(cur.order + 1, self.MAX_ORDER + 1):
                cand = self.order_list[order]
                if cand is not None and cand.weight == cur.weight:
                    leader = cand
            if leader is not cur and leader is not cur.parent and cur is not self.root:
                self.swap_nodes(cur, leader)
            cur.weight += 1
            cur = cur.parent

    def split_nyt(self, sym: int) -> _FGKNode:
        old_nyt = self.nyt
        new_nyt = _FGKNode(order=old_nyt.order - 2, weight=0, sym=_NYT, parent=old_nyt)
        leaf = _FGKNode(order=old_nyt.order - 1, weight=0, sym=sym, parent=old_nyt)
        old_nyt.sym = _INTERNAL
        old_nyt.left = new_nyt
        old_nyt.right = leaf
        self.order_list[new_nyt.order] = new_nyt
        self.order_list[leaf.order] = leaf
        self.sym_node[sym] = leaf
        self.nyt = new_nyt
        self.min_order = new_nyt.order
        return leaf

    def verify_sibling_property(self) -> bool:
        """Check non-decreasing weights by order and internal node sum consistency."""
        for order in range(self.min_order, self.MAX_ORDER):
            a = self.order_list[order]
            b = self.order_list[order + 1]
            if a is None or b is None or a.weight > b.weight:
                return False
            if a.sym == _INTERNAL:
                if a.left is None or a.right is None:
                    return False
                if a.weight != a.left.weight + a.right.weight:
                    return False
        return True


def encode_adaptive_huffman(data: bytes, verify_invariant: bool = True) -> Tuple[bytes, dict]:
    """Encode bytes using FGK Adaptive Huffman. Matches ziplab.html bitstream."""
    if not data:
        return b"", {"sibling_ok": True}

    fgk = AdaptiveHuffmanFGK()
    bw = BitWriter()
    sibling_ok = True
    check_step = max(1, len(data) // 20)

    for i, b in enumerate(data):
        existing = fgk.sym_node[b]
        if existing is not None:
            for bit in fgk.get_code_bits(existing):
                bw.write_bit(bit)
            fgk.update(existing)
        else:
            for bit in fgk.get_code_bits(fgk.nyt):
                bw.write_bit(bit)
            bw.write_bits(b, 8)
            leaf = fgk.split_nyt(b)
            fgk.update(leaf)
        if verify_invariant and i % check_step == 0 and not fgk.verify_sibling_property():
            sibling_ok = False

    if verify_invariant and not fgk.verify_sibling_property():
        sibling_ok = False

    return bw.finish(), {"sibling_ok": sibling_ok}


def decode_adaptive_huffman(payload: bytes, orig_len: int) -> bytes:
    """Decode FGK Adaptive Huffman bitstream."""
    if orig_len == 0:
        return b""

    fgk = AdaptiveHuffmanFGK()
    br = BitReader(payload)
    out = bytearray(orig_len)

    for i in range(orig_len):
        cur = fgk.root
        while cur.sym == _INTERNAL:
            nxt = cur.left if br.read_bit() == 0 else cur.right
            if nxt is None:
                raise ValueError("Corrupted FGK bitstream: invalid tree path")
            cur = nxt
        if cur.sym == _NYT:
            sym = br.read_bits(8)
            leaf = fgk.split_nyt(sym)
            fgk.update(leaf)
        else:
            sym = cur.sym
            fgk.update(cur)
        out[i] = sym

    return bytes(out)
