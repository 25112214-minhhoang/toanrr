"""ZipLab v1.0 — Discrete Math Topic 30."""

from .format import (
    MODE_ARITHMETIC,
    MODE_HUFFMAN_ADAPTIVE,
    MODE_HUFFMAN_STATIC,
    MODE_LZ77_HUFFMAN,
    MODE_NAMES,
    ZlabArchive,
    pack_directory_bytes,
    pack_zlab,
    unpack_directory_bytes,
    unpack_zlab,
)

__version__ = "1.0.0"

__all__ = [
    "__version__",
    "MODE_ARITHMETIC",
    "MODE_HUFFMAN_ADAPTIVE",
    "MODE_HUFFMAN_STATIC",
    "MODE_LZ77_HUFFMAN",
    "MODE_NAMES",
    "ZlabArchive",
    "pack_directory_bytes",
    "pack_zlab",
    "unpack_directory_bytes",
    "unpack_zlab",
]
