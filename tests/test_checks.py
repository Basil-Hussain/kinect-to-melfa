"""Joint screening, CLI exit status and fixture regressions."""

import csv
import io
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

from mimic.analysis import ROOT
from mimic.checks import RV8CRL, check_motion
from mimic.convert import main

ZERO = (0.0,) * 6


def joint(index, value):
    angles = list(ZERO)
    angles[index] = value
    return tuple(angles)


class JointTests(unittest.TestCase):
    def test_published_limits_are_inclusive(self):
        expected = [
            (-170, 170, 288),
            (-110, 110, 321),
            (0, 165, 360),
            (-200, 200, 337),
            (-120, 120, 450),
            (-360, 360, 720),
        ]
        for i, (low, high, speed) in enumerate(expected):
            with self.subTest(axis=i + 1):
                self.assertEqual(RV8CRL[i].speed, speed)
                for angle in (low, high):
                    self.assertEqual(list(check_motion([(1, joint(i, angle))], 1)), [])
                for angle in (low - 0.01, high + 0.01):
                    problems = list(check_motion([(1, joint(i, angle))], 1))
                    self.assertEqual(len(problems), 1)
                    self.assertIn(f"frame 1 J{i + 1}", problems[0])

    def test_stride_and_nonuniform_time(self):
        # At 10 Hz, 30 degrees over 3 frames is exactly 100 deg/s.
        points = [(5, ZERO), (8, joint(0, 30)), (9, ZERO)]
        problems = list(check_motion(points, 0.1, 100))
        self.assertEqual(len(problems), 1)
        self.assertIn("frame 9 J1: 300.000 deg/s", problems[0])

    def test_multiturn_joint_keeps_unwrapped_difference(self):
        points = [(1, joint(5, -350)), (2, joint(5, 350))]
        self.assertEqual(list(check_motion(points, 1)), [])
        self.assertIn("700.000 deg/s", next(check_motion(points, 1, 200)))

    def test_high_threshold_cannot_hide_nominal_speed_violation(self):
        points = [(1, ZERO), (2, joint(1, -50))]
        self.assertIn("exceeds 321 deg/s", next(check_motion(points, 0.1, 999)))

    def test_rate_equal_to_limit_is_allowed(self):
        self.assertEqual(list(check_motion([(1, ZERO), (2, joint(0, 144))], 0.5)), [])

    def test_reject_invalid_inputs(self):
        for bad in (0, -1, float("inf"), float("nan")):
            with self.subTest(interval=bad), self.assertRaises(ValueError):
                list(check_motion([(1, ZERO)], bad))
            with self.subTest(rate=bad), self.assertRaises(ValueError):
                list(check_motion([(1, ZERO)], 1, bad))
        for point in [(1, ZERO), (0, ZERO), (2, (0,)), (2, joint(4, float("nan")))]:
            with self.subTest(point=point), self.assertRaises(ValueError):
                list(check_motion([(1, ZERO), point], 1))


class ConverterTests(unittest.TestCase):
    def invoke(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            try:
                code = main(list(args))
            except SystemExit as exc:
                code = exc.code
        return code, out.getvalue(), err.getvalue()

    def test_default_conversion_and_checked_csv_are_identical(self):
        path = str(ROOT / "data/capture.bvh")
        code, csv_text, log = self.invoke(path)
        self.assertEqual((code, log), (0, ""))
        code, checked, log = self.invoke(path, "--check")
        self.assertEqual(code, 1)
        self.assertEqual(csv_text, checked)
        self.assertEqual(len(list(csv.DictReader(checked.splitlines()))), 303)
        self.assertEqual(log.count("outside"), 5)
        self.assertIn("frame 150 J2: 111.209", log)
        self.assertIn("frame 164 J5: 472.422 deg/s", log)

    def test_station_jumps_in_both_directions(self):
        result = subprocess.run(
            [sys.executable, "-m", "mimic.convert", "--station", "--check"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 1)
        self.assertEqual(len(list(csv.DictReader(result.stdout.splitlines()))), 96)
        self.assertEqual(result.stderr.count("exceeds"), 4)
        for expected in (
            "target 45, frame 150 J2: 977.301",
            "target 46, frame 153 J2: 985.901",
            "target 61, frame 198 J5: 630.101",
            "target 62, frame 201 J5: 671.801",
        ):
            self.assertIn(expected, result.stderr)
        self.assertNotIn("outside", result.stderr)

    def test_custom_recording_and_stricter_threshold(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "motion.bvh"
            path.write_text(
                "HIERARCHY\nROOT RightArm\n{\nCHANNELS 3 Zrotation Xrotation Yrotation\n"
                "JOINT RightForeArm\n{\nCHANNELS 1 Yrotation\n"
                "JOINT RightHand\n{\nCHANNELS 1 Yrotation\n}\n}\n}\n"
                "MOTION\nFrames: 3\nFrame Time: 0.1\n"
                "0 0 0 0 0\n0 10 0 0 0\n0 20 0 0 0\n",
                encoding="utf-8",
            )
            args = [str(path), "--stride", "2"]
            self.assertEqual(self.invoke(*args, "--check")[0], 0)
            self.assertEqual(self.invoke(*args, "--max-deg-s", "100")[0], 0)
            code, _, err = self.invoke(*args, "--max-deg-s", "90")
            self.assertEqual(code, 1)
            self.assertIn("frame 3 J1: 100.000 deg/s", err)

    def test_errors_do_not_emit_partial_csv(self):
        path = str(ROOT / "data/arm.bvh")
        for args in [
            [path, "--max-deg-s", rate] for rate in ("nan", "inf", "-1", "0")
        ] + [["--station", "--stride", "2"], [path, "--station"], ["--check"]]:
            with self.subTest(args=args):
                code, out, err = self.invoke(*args)
                self.assertEqual((code, out), (2, ""))
                self.assertIn("error:", err)


if __name__ == "__main__":
    unittest.main()
