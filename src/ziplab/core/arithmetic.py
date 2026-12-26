"""Extension: 30-bit integer Arithmetic Coding with scaled cumulative frequencies."""

from __future__ import annotations

from typing import List, Tuple

from .bitio import BitReader, BitWriter

_AC_TOP = 1 << 30
_AC_HALF = 1 << 29
_AC_Q = 1 << 28
_AC_3Q = 3 * _AC_Q
_MAX_TOTAL = 16000


def _build_scaled_freq(data: bytes) -> Tuple[List[int], List[int], int]:
    raw = [0] * 256
    for b in data:
        raw[b] += 1

    scaled = [0] * 256
    total = 0
    if len(data) <= _MAX_TOTAL:
        for i in range(256):
            scaled[i] = raw[i]
            total += raw[i]
    else:
        scale = _MAX_TOTAL / len(data)
        for i in range(256):
            if raw[i] > 0:
                scaled[i] = max(1, int(raw[i] * scale))
                total += scaled[i]

    cum = [0] * 257
    for i in range(256):
        cum[i + 1] = cum[i] + scaled[i]
    return scaled, cum, total


def encode_arithmetic(data: bytes) -> Tuple[bytes, dict]:
    """Encode bytes using 30-bit integer Arithmetic Coding. Matches ziplab.html."""
    if not data:
        return b"", {}

    scaled, cum, total = _build_scaled_freq(data)
    active = [(sym, f) for sym, f in enumerate(scaled) if f > 0]

    bw = BitWriter()
    bw.write_bits(len(active), 16)
    for sym, f in active:
        bw.write_bits(sym, 8)
        bw.write_bits(f, 16)

    low = 0
    high = _AC_TOP - 1
    pending = 0

    def emit(bit: int) -> None:
        nonlocal pending
        bw.write_bit(bit)
        while pending > 0:
            bw.write_bit(bit ^ 1)
            pending -= 1

    for s in data:
        rng = high - low + 1
        high = low + (rng * cum[s + 1]) // total - 1
        low = low + (rng * cum[s]) // total
        while True:
            if high < _AC_HALF:
                emit(0)
                low *= 2
                high = high * 2 + 1
            elif low >= _AC_HALF:
                emit(1)
                low = (low - _AC_HALF) * 2
                high = (high - _AC_HALF) * 2 + 1
            elif low >= _AC_Q and high < _AC_3Q:
                pending += 1
                low = (low - _AC_Q) * 2
                high = (high - _AC_Q) * 2 + 1
            else:
                break

    pending += 1
    emit(0 if low < _AC_Q else 1)
    return bw.finish(), {"total_freq": total, "alphabet_size": len(active)}


def decode_arithmetic(payload: bytes, orig_len: int) -> bytes:
    """Decode 30-bit integer Arithmetic Coding bitstream."""
    if orig_len == 0:
        return b""

    br = BitReader(payload)
    active_count = br.read_bits(16)
    scaled = [0] * 256
    for _ in range(active_count):
        sym = br.read_bits(8)
        f = br.read_bits(16)
        scaled[sym] = f

    cum = [0] * 257
    for i in range(256):
        cum[i + 1] = cum[i] + scaled[i]
    total = cum[256]
    if total <= 0:
        raise ValueError("Corrupted Arithmetic Coding header: total frequency is 0")

    low = 0
    high = _AC_TOP - 1
    val = br.read_bits(30)
    out = bytearray(orig_len)

    for i in range(orig_len):
        rng = high - low + 1
        sc = ((val - low + 1) * total - 1) // rng
        lo, hi = 0, 255
        while lo < hi:
            mid = (lo + hi + 1) >> 1
            if cum[mid] <= sc:
                lo = mid
            else:
                hi = mid - 1
        s = lo
        out[i] = s
        high = low + (rng * cum[s + 1]) // total - 1
        low = low + (rng * cum[s]) // total
        while True:
            if high < _AC_HALF:
                low *= 2
                high = high * 2 + 1
                val = val * 2 + br.read_bit()
            elif low >= _AC_HALF:
                low = (low - _AC_HALF) * 2
                high = (high - _AC_HALF) * 2 + 1
                val = (val - _AC_HALF) * 2 + br.read_bit()
            elif low >= _AC_Q and high < _AC_3Q:
                low = (low - _AC_Q) * 2
                high = (high - _AC_Q) * 2 + 1
                val = (val - _AC_Q) * 2 + br.read_bit()
            else:
                break

    return bytes(out)
