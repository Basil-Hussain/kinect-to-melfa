"""Convert a compatible BVH file to a joint-angle CSV for offline inspection."""

import argparse
import csv
import sys
from pathlib import Path

from .analysis import map_frame, rotations, run
from .bvh import Motion, load
from .checks import check_motion


def convert(motion: Motion, start: int = 1, stride: int = 1):
    """Yield frame number, capture time and six angles. Index frames from 1."""
    if not 1 <= start <= len(motion.samples) or stride < 1:
        raise ValueError("Use a start frame within the recording and a positive stride")
    values = rotations(motion)
    for idx in range(start - 1, len(values), stride):
        yield (idx + 1, round(idx * motion.interval, 7), *map_frame(values[idx]))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="Checks use capture timing only. They cannot certify physical execution.",
    )
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument(
        "input",
        nargs="?",
        type=Path,
        help="BVH with the project's right-arm joint names",
    )
    source.add_argument(
        "--station",
        action="store_true",
        help="use the project's 96 saved RoboDK targets on the BVH timeline",
    )
    parser.add_argument(
        "--start", type=int, default=1, help="first source frame (1-based)"
    )
    parser.add_argument("--stride", type=int, default=1, help="retain every Nth frame")
    parser.add_argument(
        "--check",
        action="store_true",
        help="screen RV-8CRL angles and rates, report to stderr and exit 1 on findings",
    )
    parser.add_argument(
        "--max-deg-s",
        type=float,
        metavar="RATE",
        help="also flag rates above this positive threshold in deg/s (implies --check)",
    )
    args = parser.parse_args(argv)
    checking = args.check or args.max_deg_s is not None
    findings = []
    try:
        if args.station:
            if args.start != 1 or args.stride != 1:
                parser.error("--start and --stride apply only to BVH input")
            motion, samples, _ = run()
            rows = [(s.frame, round(s.seconds, 7), *s.stored) for s in samples]
        else:
            motion = load(args.input)
            rows = list(convert(motion, args.start, args.stride))
        if checking:
            points = ((row[0], row[2:]) for row in rows)
            findings = list(
                check_motion(
                    points, motion.interval, args.max_deg_s, station=args.station
                )
            )
    except (ValueError, OSError) as exc:
        parser.error(str(exc))

    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["frame", "capture_s", *(f"j{j}_deg" for j in range(1, 7))])
    writer.writerows(rows)
    if checking:
        for finding in findings:
            print(finding, file=sys.stderr)
        print(
            f"RV-8CRL: {len(rows)} rows checked, {len(findings)} flagged values or rates. "
            "Rates use capture timing only. This check cannot establish safe operation.",
            file=sys.stderr,
        )
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
