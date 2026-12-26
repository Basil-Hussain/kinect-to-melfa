import tempfile
import unittest
from pathlib import Path

from mimic.__main__ import outputs
from mimic.analysis import FRAMES, ROOT, Sample, check_export, map_frame, rotations, run
from mimic.bvh import load
from mimic.convert import convert
from mimic.station import read_targets


class ProjectTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.motion, cls.samples, cls.labels = run()

    def test_capture_and_arm_subset(self):
        self.assertEqual(len(self.motion.channels), 108)
        self.assertEqual(len(self.motion.samples), 303)
        self.assertAlmostEqual(self.motion.interval, 0.0333333)
        arm = load(ROOT / "data/arm.bvh")
        self.assertEqual(len(arm.channels), 30)
        for wide, reduced in zip(rotations(self.motion), rotations(arm), strict=True):
            for a, b in zip(wide, reduced, strict=True):
                self.assertAlmostEqual(a, b, delta=0.00001)

    def test_first_frame_mapping(self):
        first = map_frame(rotations(self.motion)[0])
        self.assertEqual(first, (43.4504, -2.43367, 23.8791, 0, 0.202821, 0))
        for actual, expected in zip(
            self.samples[0].stored, (43.45, -2.43, 23.87, 0, 0.2, 0)
        ):
            self.assertAlmostEqual(actual, expected, places=7)

    def test_uniform_resampling_is_configurable(self):
        rows = list(convert(self.motion, start=21, stride=3))
        self.assertEqual([r[0] for r in rows], list(FRAMES[1:]))
        self.assertEqual(rows[-1][2:], self.samples[-1].mapped)

    def test_sampling_parameters(self):
        for start, stride in [(0, 1), (304, 1), (1, 0), (10, -3)]:
            with (
                self.subTest(start=start, stride=stride),
                self.assertRaises(ValueError),
            ):
                list(convert(self.motion, start=start, stride=stride))

    def test_sampling(self):
        self.assertEqual(len(FRAMES), 96)
        self.assertEqual(FRAMES[:3], (1, 21, 24))
        self.assertEqual(FRAMES[-1], 303)
        self.assertEqual(self.samples[0].seconds, 0)
        self.assertAlmostEqual(self.samples[-1].seconds, 302 * 0.0333333)

    def test_export_labels_are_incomplete(self):
        self.assertEqual(self.labels, (255, 255))

    def test_known_deviations(self):
        self.assertEqual(
            [(s.number, s.frame, s.flags) for s in self.samples if s.flags],
            [(34, 117, (5,)), (45, 150, (2,)), (61, 198, (5,))],
        )
        self.assertAlmostEqual(self.samples[44].differences[1], -100.009)
        self.assertEqual(sum(not s.flags for s in self.samples), 93)
        for s in self.samples:
            self.assertLess(max(abs(s.stored[3]), abs(s.stored[5])), 1e-8)

    def test_tolerance_boundary(self):
        point = Sample(1, 1, 0, (0.0, 0.0), (0.01, -0.010001))
        self.assertEqual(point.flags, (2,))

    def test_checked_in_outputs(self):
        for name, content in outputs(self.samples).items():
            with self.subTest(name=name):
                self.assertEqual((ROOT / name).read_text(encoding="utf-8"), content)

    def test_export_values_checked_even_when_labels_are_damaged(self):
        rows = (ROOT / "data/angles/angles_spray_j3.txt").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "angles.txt"
            path.write_text(rows.replace("'25.944'", "'125.944'"), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Angle mismatch"):
                check_export(path, rotations(self.motion), 3)


class ImportTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "example.bvh"

    def write_bvh(self, row, count=1):
        self.path.write_text(
            "HIERARCHY\nROOT Rig\n{\nOFFSET 0 0 0\n"
            "CHANNELS 3 Zrotation Yrotation Xrotation\n}\nMOTION\n"
            f"Frames: {count}\nFrame Time: 0.04\n{row}\n",
            encoding="utf-8",
        )

    def test_named_channels(self):
        self.write_bvh("1 2 3")
        motion = load(self.path)
        self.assertEqual(motion.column("Rig", "Xrotation"), (3.0,))
        with self.assertRaisesRegex(ValueError, "RightArm"):
            motion.column("RightArm", "Yrotation")

    def test_reject_missing_and_nonfinite_values(self):
        for row in ("1 2", "0 1 inf", "nan 1 2", "0 0 1 1"):
            with self.subTest(row=row), self.assertRaises(ValueError):
                self.write_bvh(row)
                load(self.path)

    def test_reject_incomplete_recording(self):
        self.write_bvh("1 2 3", 2)
        with self.assertRaisesRegex(ValueError, "Expected 2 frames"):
            load(self.path)

    def test_reject_other_station_files(self):
        self.path.write_bytes(b"unknown station")
        with self.assertRaisesRegex(ValueError, "original"):
            read_targets(self.path)


if __name__ == "__main__":
    unittest.main()
