"""Read-only extraction for exactly the archived RV-8CRL project station."""

import hashlib
import math
import struct
import zlib
from pathlib import Path

# This layout is specific to this save. Fail closed for any other file.
STATION_SHA256 = "82d3b769a07172709e1bf4c82127771d320cf9869d69d19f1a644c2d45000b28"


def read_targets(path: Path) -> list[tuple[float, ...]]:
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != STATION_SHA256:
        raise ValueError("Expected the original, unmodified rv8crl.rdk")
    data = zlib.decompress(raw[4:])
    if len(data) != int.from_bytes(raw[:4], "big"):
        raise ValueError("Unexpected size for station data")

    targets = []
    offset = 0
    for number in range(1, 97):
        label = f"Target {number}".encode("utf-16-le")
        tag = struct.pack("<I", len(label)) + label
        pos = data.index(tag, offset) + len(tag)
        # Seven bytes of metadata precede a joint count and six doubles.
        count, *angles = struct.unpack_from("<I6d", data, pos + 7)
        if count != 6 or not all(map(math.isfinite, angles)):
            raise ValueError(f"Unexpected data at target {number}")
        targets.append(tuple(angles))
        offset = pos + 7 + struct.calcsize("<I6d")
    return targets
