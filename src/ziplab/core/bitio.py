"""Low-level bit I/O (MSB-first) and IEEE 802.3 CRC-32 implemented from scratch."""

from __future__ import annotations

from typing import List


def _make_crc32_table() -> List[int]:
    table: List[int] = []
    for i in range(256):
        c = i
        for _ in range(8):
            if c & 1:
                c = 0xEDB88320 ^ (c >> 1)
            else:
                c >>= 1
        table.append(c & 0xFFFFFFFF)
    return table


_CRC32_TABLE = _make_crc32_table()


def crc32_ieee(data: bytes | bytearray | memoryview) -> int:
    """Compute IEEE 802.3 CRC-32 without calling zlib."""
    c = 0xFFFFFFFF
    table = _CRC32_TABLE
    for b in data:
        c = table[(c ^ b) & 0xFF] ^ (c >> 8)
    return (c ^ 0xFFFFFFFF) & 0xFFFFFFFF


class BitWriter:
    """MSB-first bit stream writer matching ziplab.html."""

    def __init__(self) -> None:
        self._bytes = bytearray()
        self._cur = 0
        self._bits = 0

    def write_bit(self, bit: int) -> None:
        self._cur = ((self._cur << 1) | (bit & 1)) & 0xFF
        self._bits += 1
        if self._bits == 8:
            self._bytes.append(self._cur)
            self._cur = 0
            self._bits = 0

    def write_bits(self, value: int, num_bits: int) -> None:
        if num_bits <= 0:
            return
        for i in range(num_bits - 1, -1, -1):
            self.write_bit((value >> i) & 1)

    def finish(self) -> bytes:
        if self._bits > 0:
            self._bytes.append((self._cur << (8 - self._bits)) & 0xFF)
            self._cur = 0
            self._bits = 0
        return bytes(self._bytes)


class BitReader:
    """MSB-first bit stream reader matching ziplab.html."""

    def __init__(self, data: bytes | bytearray | memoryview, offset: int = 0) -> None:
        self._data = data
        self._pos = offset
        self._cur = 0
        self._bits = 0

    def read_bit(self) -> int:
        if self._bits == 0:
            if self._pos < len(self._data):
                self._cur = self._data[self._pos]
                self._pos += 1
            else:
                self._cur = 0
            self._bits = 8
        self._bits -= 1
        return (self._cur >> self._bits) & 1

    def read_bits(self, num_bits: int) -> int:
        val = 0
        for _ in range(num_bits):
            val = (val << 1) | self.read_bit()
        return val
