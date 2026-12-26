"""Trace a recorded arm sweep through two exports and a saved simulation."""

import ast
import re
from dataclasses import dataclass
from pathlib import Path

from .bvh import Motion, load
from .station import read_targets

# Editable installs use the checkout. Wheel users can run project commands
# from a separate checkout without bundling recordings in the software package.
ROOT = Path(__file__).resolve().parents[1]
if not (ROOT / "data/capture.bvh").is_file():
    ROOT = Path.cwd()
FRAMES = (1, *range(21, 304, 3))  # One-based frame numbers in this recording
TOLERANCE = 0.01  # degrees
CHANNELS = (
    ("RightArm", "Zrotation"),  # present only in the three-angle arm export
    ("RightArm", "Xrotation"),
    ("RightArm", "Yrotation"),
    ("RightForeArm", "Yrotation"),
    ("RightHand", "Yrotation"),
)


@dataclass(frozen=True)
class Sample:
    number: int
    frame: int
    seconds: float
    mapped: tuple[float, ...]
    stored: tuple[float, ...]

    @property
    def differences(self) -> tuple[float, ...]:
        return tuple(b - a for a, b in zip(self.mapped, self.stored, strict=True))

    @property
    def flags(self) -> tuple[int, ...]:
        return tuple(j for j, d in enumerate(self.differences, 1) if abs(d) > TOLERANCE)


def rotations(motion: Motion) -> list[tuple[float, ...]]:
    columns = [motion.column(*key) for key in CHANNELS]
    return list(zip(*columns, strict=True))


def map_frame(rot: tuple[float, ...]) -> tuple[float, ...]:
    """Reconstruct the station's direct channel mapping, including its fixed axes."""
    _, arm_x, arm_y, elbow_y, hand_y = rot
    return arm_x, arm_y, elbow_y, 0.0, hand_y, 0.0


def check_export(path: Path, source: list[tuple[float, ...]], arm_axes: int) -> int:
    """Validate numeric rows by order, then separately check surviving labels."""
    text = path.read_text(encoding="utf-8")
    # Some frame headings are truncated or glued onto the previous line.
    records = re.findall(r"Joint ([\d, ]+): (\[[^\]\n]+\])", text)
    layout = ("1, 2, 3", "4", "5") if arm_axes == 3 else ("1, 2", "3", "5")
    if len(records) != len(source) * 3:
        raise ValueError(f"Unexpected joint group count in {path.name}")
    for i, frame in enumerate(source):
        group = records[3 * i : 3 * i + 3]
        if tuple(key for key, _ in group) != layout:
            raise ValueError(f"Unexpected layout in {path.name} at frame {i + 1}")
        values = tuple(float(v) for _, row in group for v in ast.literal_eval(row))
        expected = frame[3 - arm_axes :]
        if len(values) != len(expected) or not all(
            abs(x - y) <= 0.001 for x, y in zip(values, expected)
        ):
            raise ValueError(f"Angle mismatch in {path.name} at frame {i + 1}")
    labels = list(re.finditer(r"Frame (\d+):", text))
    for label in labels:
        if text.count("Joint ", 0, label.start()) != 3 * (int(label[1]) - 1):
            raise ValueError(f"Misaligned label {label[1]} in {path.name}")
    return len(labels)


def run() -> tuple[Motion, list[Sample], tuple[int, int]]:
    if not (ROOT / "data/capture.bvh").is_file():
        raise FileNotFoundError(
            "This command requires project data. Run from a kinect-to-melfa "
            "checkout or install it there with python -m pip install -e ."
        )
    capture = load(ROOT / "data/capture.bvh")
    arm = load(ROOT / "data/arm.bvh")
    source = rotations(capture)
    if len(source) != 303 or abs(capture.interval - arm.interval) > 1e-6:
        raise ValueError("Unexpected capture length or timing")
    for frame, (wide, reduced) in enumerate(
        zip(source, rotations(arm), strict=True), 1
    ):
        if any(abs(a - b) > 0.00001 for a, b in zip(wide, reduced)):
            raise ValueError(f"Changed selected channels at frame {frame}")
    folder = ROOT / "data/angles"
    counts = (
        check_export(folder / "angles_spray_j3.txt", source, 3),
        check_export(folder / "angles_spray_noj3.txt", source, 2),
    )
    stored = read_targets(ROOT / "stations/rv8crl.rdk")
    samples = [
        Sample(i, f, (f - 1) * capture.interval, map_frame(source[f - 1]), target)
        for i, (f, target) in enumerate(zip(FRAMES, stored, strict=True), 1)
    ]
    return capture, samples, counts
