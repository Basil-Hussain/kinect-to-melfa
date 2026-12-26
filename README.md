# Kinect to MELFA

[![CI](https://github.com/Basil-Hussain/kinect-to-melfa/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Basil-Hussain/kinect-to-melfa/actions/workflows/ci.yml)

**Programming an industrial robot from a human spray-painting gesture**

We recorded an arm sweep with a Kinect, converted the motion into joint angles in Python and inspected the result in RoboDK. Our team also demonstrated paint-free motion on a six-axis Mitsubishi MELFA RV-8CRL in the lab.

**[Interactive portfolio](https://basil-hussain.github.io/kinect-to-melfa/)** · [Motion comparisons](https://basil-hussain.github.io/kinect-to-melfa/#comparisons) · [Joint explorer](https://basil-hussain.github.io/kinect-to-melfa/#explore) · [Engineering notes](docs/engineering.md) · [All 96 targets](results/targets.csv)

[![Three separate project clips showing BVH skeleton playback, a simulated paint booth and a Mitsubishi robot moving in the lab](docs/media/demo.gif)](https://basil-hussain.github.io/kinect-to-melfa/)

*These clips show separate project stages. The lab video documents physical motion. The numerical comparison below uses the saved simulation.*

**Basil Hussain · My contribution**

I worked on the Kinect capture setup, wrote Python routines to extract and convert motion data, and prepared the recordings for comparison with robot targets.

## Human and robot, side by side

Select a preview to watch the motion. The human demonstration appears on the left. The right shows a RoboDK simulation or, for spray painting, a separately recorded lab trial.

| [▶ Hello wave · 8.1 s](https://basil-hussain.github.io/kinect-to-melfa/#hello) | [▶ Shoulder motion · 8.5 s](https://basil-hussain.github.io/kinect-to-melfa/#shoulder) | [▶ Spray painting · 10.4 s](https://basil-hussain.github.io/kinect-to-melfa/#spray) |
| :---: | :---: | :---: |
| [![A person lifts a hand to wave beside a RoboDK arm tracing the arc of the gesture.](docs/media/hello.jpg)](https://basil-hussain.github.io/kinect-to-melfa/#hello) | [![An outstretched arm swings from the shoulder beside the simulated robot.](docs/media/shoulder.jpg)](https://basil-hussain.github.io/kinect-to-melfa/#shoulder) | [![A human spray-painting gesture beside a separately recorded paint-free RV-8CRL lab test.](docs/media/spray.jpg)](https://basil-hussain.github.io/kinect-to-melfa/#spray) |

## What the comparison revealed

The capture contains **303 frames** at about 30 Hz. We traced four active robot axes to upper-arm, forearm and hand rotations. The station stores **96 targets**. All six joint values agree with the reconstructed mapping within 0.01° at **93 targets**.

The largest discrepancy is easy to miss in a video. At target 45, the saved J2 angle falls from 108.93° to 11.20°, then rises to 109.79°. The original demonstration stays near 110°. The comparison flags that change and two smaller differences for review.

![Joint 2 at targets 40 to 50. At target 45, the source shows 111.209 degrees and the station stores 11.20 degrees.](results/target-45.svg)

[Inspect the three differences](results/differences.csv) · [Open the RoboDK station guide](stations/README.md)

## Run it locally

Use Python 3.10 or newer. The analysis runs offline with the standard library. No robot, Kinect or RoboDK installation is required.

```bash
git clone https://github.com/Basil-Hussain/kinect-to-melfa.git
cd kinect-to-melfa
python -m mimic --check
python -m unittest discover -s tests -v
```

Use the [live joint explorer](https://basil-hussain.github.io/kinect-to-melfa/#explore) or open `docs/index.html` in your downloaded folder. Select **T34**, **T45** or **T61** to inspect the affected joint, or play through the full sequence.

To convert every frame of a compatible recording or rebuild the example outputs, run these commands from the repository root.

```bash
python -m mimic.convert data/capture.bvh > sweep.csv
python -m mimic --export
python tools/plot_review.py
```

### Check a motion for joint limits and jumps

Install the two commands from the repository root in a Python 3.10+ virtual environment. The package has no third-party runtime dependencies.

```bash
python -m pip install -e .
mimic --check
```

`mimic --check` verifies that the published results can be reproduced. The [CI workflow](.github/workflows/ci.yml) runs this check and the tests on every push and pull request.

`mimic-convert --check` screens the six joint angles and their rates of change. To try it without installing, replace `mimic-convert` with `python -m mimic.convert`.

```bash
mimic-convert data/capture.bvh --check > sweep.csv
mimic-convert --station --check > station.csv
```

**Both examples intentionally return exit code 1.** The mapped capture has five J2 range violations and one J5 rate warning. The saved station has four rate warnings, entering and leaving targets 45 and 61. The converter writes the full CSV to standard output and sends findings to standard error. Exit code 0 means the conversion completed without findings. Code 2 indicates invalid input or arguments.

For a stricter rate threshold, use `mimic-convert data/capture.bvh --max-deg-s 180 > sweep.csv`. This enables checking and keeps any lower per-axis limit. The project analysis and `--station` need the data in this checkout.

**Offline review only.** Rates use capture timestamps. The [engineering notes](docs/engineering.md#joint-limits-and-rate-checks) explain the assumptions and why these checks cannot establish that a robot path is safe to execute.

## Project files

| Start here | What you can inspect |
| --- | --- |
| [Capture and exports](data/) | Full and reduced BVH recordings, plus both original angle exports |
| [Python analysis](mimic/) | Named-channel parsing, joint mapping, station extraction and comparison |
| [RoboDK projects](stations/) | The matched RV-8CRL station and seven separate motion studies |
| [Original experiments](experiments/) | Student prototypes, shoulder tests, coordinate trials and shape captures |
| [Results](results/) and [tests](tests/) | Every target, its source frame, the three differences and regression checks |

The capstone files are preserved alongside a later Python reconstruction and interactive viewer. The comparison measures agreement between files. The project did not measure physical tracking error or paint quality. **Use these files for offline study only.** The stored targets contain unexplained jumps.

## Team

**Basil Wahid Hussain · Dinaz Shaukat Kazi**

B.E. Robotics and Automation Engineering, K. K. Wagh Institute of Engineering Education & Research, Nashik, India · 2023–24

Prof. Dr. P. J. Pawar supervised the capstone. Vijay Deore at Gabriel India Limited provided industrial guidance.

## License

The [MIT License](LICENSE) covers the original software in `mimic/`, `tools/`, `tests/`, the interactive viewer code and their software documentation. It grants no additional rights to the recordings, station files, media, archived student experiments or third-party materials.
