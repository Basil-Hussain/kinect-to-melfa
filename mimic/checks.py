"""Offline screening of RV-8CRL joint values against nominal specifications."""

from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class Axis:
    low: float
    high: float
    speed: float


# Mitsubishi Electric BFP-A3678-T, Table 2-1, RV-8CRL column.
# Standard installation. Angles in degrees and nominal maximum speeds in deg/s.
RV8CRL = (
    Axis(-170, 170, 288),
    Axis(-110, 110, 321),
    Axis(0, 165, 360),
    Axis(-200, 200, 337),
    Axis(-120, 120, 450),
    Axis(-360, 360, 720),
)


def check_motion(
    points: Iterable[tuple[int, tuple[float, ...]]],
    interval: float,
    max_deg_s: float | None = None,
    *,
    station: bool = False,
) -> Iterator[str]:
    """Check emitted points using frame numbers and the original capture clock."""
    if not isfinite(interval) or interval <= 0:
        raise ValueError("Frame time must be finite and positive")
    if max_deg_s is not None and (not isfinite(max_deg_s) or max_deg_s <= 0):
        raise ValueError("--max-deg-s must be finite and positive")

    previous = None
    previous_frame = 0
    for number, (frame, angles) in enumerate(points, 1):
        if frame <= previous_frame:
            raise ValueError("Expected strictly increasing positive frame numbers")
        if len(angles) != len(RV8CRL) or not all(map(isfinite, angles)):
            raise ValueError(f"Frame {frame} needs six finite joint angles")
        elapsed = (frame - previous_frame) * interval
        if not isfinite(elapsed):
            raise ValueError("Non-finite elapsed time")
        label = f"target {number}, frame {frame}" if station else f"frame {frame}"
        for j, (angle, axis) in enumerate(zip(angles, RV8CRL, strict=True), 1):
            if not axis.low <= angle <= axis.high:
                yield (
                    f"{label} J{j}: {angle:.6g} deg outside "
                    f"[{axis.low}, {axis.high}] deg"
                )
            if previous is None:
                continue
            # Keep the commanded difference. Wrapping could hide multi-turn moves.
            speed = abs(angle - previous[j - 1]) / elapsed
            limit = axis.speed if max_deg_s is None else min(axis.speed, max_deg_s)
            if speed > limit:
                yield (
                    f"{label} J{j}: {speed:.3f} deg/s exceeds {limit:g} deg/s "
                    f"(from frame {previous_frame}, dt={elapsed:.7g} s)"
                )
        previous, previous_frame = angles, frame
