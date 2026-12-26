"""Pure from-scratch compression algorithms (R1: zero external compression libraries)."""

from .arithmetic import decode_arithmetic, encode_arithmetic
from .bitio import BitReader, BitWriter, crc32_ieee
from .fgk import AdaptiveHuffmanFGK, decode_adaptive_huffman, encode_adaptive_huffman
from .heap import MinHeap
from .huffman import (
    EntropyReport,
    HuffmanNode,
    analyze_entropy,
    build_canonical_codes,
    build_huffman_from_freq,
    decode_static_huffman,
    encode_static_huffman,
    format_symbol,
    render_tree_ascii,
)
from .lz77 import decode_lz77_huffman, encode_lz77_huffman

__all__ = [
    "AdaptiveHuffmanFGK",
    "BitReader",
    "BitWriter",
    "EntropyReport",
    "HuffmanNode",
    "MinHeap",
    "analyze_entropy",
    "build_canonical_codes",
    "build_huffman_from_freq",
    "crc32_ieee",
    "decode_adaptive_huffman",
    "decode_arithmetic",
    "decode_lz77_huffman",
    "decode_static_huffman",
    "encode_adaptive_huffman",
    "encode_arithmetic",
    "encode_lz77_huffman",
    "encode_static_huffman",
    "format_symbol",
    "render_tree_ascii",
]
