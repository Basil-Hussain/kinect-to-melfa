"""Read named motion channels directly from a Biovision Hierarchy file."""

from dataclasses import dataclass
from math import isfinite
from pathlib import Path


@dataclass(frozen=True)
class Motion:
    channels: tuple[tuple[str, str], ...]
    interval: float
    samples: tuple[tuple[float, ...], ...]

    def column(self, joint: str, channel: str) -> tuple[float, ...]:
        """Select a joint-local column, regardless of the BVH rotation order."""
        key = joint, channel
        if self.channels.count(key) != 1:
            raise ValueError(f"Expected one {joint}.{channel} channel")
        index = self.channels.index(key)
        return tuple(frame[index] for frame in self.samples)


def load(path: Path) -> Motion:
    """Load the line-oriented BVH exports used in this project, one row per frame."""
    lines = iter(
        line.strip()
        for line in path.read_text(encoding="utf-8-sig").splitlines()
        if line.strip()
    )
    if next(lines, None) != "HIERARCHY":
        raise ValueError("Missing HIERARCHY")
    channels = []
    joint = None
    for line in lines:
        fields = line.split()
        if fields[0] in ("ROOT", "JOINT"):
            joint = " ".join(fields[1:])
        elif fields[0] == "CHANNELS":
            if not joint or len(fields) < 2 or int(fields[1]) != len(fields) - 2:
                raise ValueError(f"Bad channel declaration: {line}")
            channels.extend((joint, axis) for axis in fields[2:])
            joint = None
        elif line == "MOTION":
            break
    else:
        raise ValueError("Missing MOTION section")

    count = int(next(lines, "").removeprefix("Frames:").strip())
    interval = float(next(lines, "").removeprefix("Frame Time:").strip())
    if not channels or count < 1 or not (isfinite(interval) and interval > 0):
        raise ValueError("Expected motion channels, frames and a positive frame time")
    samples = []
    for index, line in enumerate(lines, start=1):
        row = tuple(map(float, line.split()))
        if len(row) != len(channels) or not all(map(isfinite, row)):
            raise ValueError(f"Frame {index} needs {len(channels)} finite values")
        samples.append(row)
    if len(samples) != count:
        raise ValueError(f"Expected {count} frames, found {len(samples)}")
    return Motion(tuple(channels), interval, tuple(samples))
