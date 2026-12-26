"""Convert a compatible BVH file to a joint-angle CSV for offline inspection."""

import argparse
import csv
import sys
from pathlib import Path

from .analysis import map_frame, rotations
from .bvh import Motion, load


def convert(motion: Motion, start: int = 1, stride: int = 1):
    """Yield frame number, capture time and six angles. Index frames from 1."""
    if not 1 <= start <= len(motion.samples) or stride < 1:
        raise ValueError("Use a start frame within the recording and a positive stride")
    values = rotations(motion)
    for idx in range(start - 1, len(values), stride):
        yield (idx + 1, round(idx * motion.interval, 7), *map_frame(values[idx]))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "input", type=Path, help="BVH with the project's right-arm joint names"
    )
    parser.add_argument(
        "--start", type=int, default=1, help="first source frame (1-based)"
    )
    parser.add_argument("--stride", type=int, default=1, help="retain every Nth frame")
    args = parser.parse_args()
    try:
        rows = list(convert(load(args.input), args.start, args.stride))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(
        [
            "frame",
            "capture_s",
            "j1_deg",
            "j2_deg",
            "j3_deg",
            "j4_deg",
            "j5_deg",
            "j6_deg",
        ]
    )
    writer.writerows(rows)


if __name__ == "__main__":
    main()
