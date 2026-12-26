# Kinect to MELFA

**Programming an industrial robot from a human spray-painting gesture**

We recorded an arm sweep with a Kinect, converted the motion into joint angles in Python and inspected the result in RoboDK. Our team also demonstrated paint-free motion on a six-axis Mitsubishi MELFA RV-8CRL in the lab.

**[Watch the robot and explore the joint data](https://basil-hussain.github.io/kinect-to-melfa/)** · [Engineering notes](docs/engineering.md) · [All 96 targets](results/targets.csv)

[![Three separate project clips showing BVH skeleton playback, a simulated paint booth and a Mitsubishi robot moving in the lab](docs/media/demo.gif)](https://basil-hussain.github.io/kinect-to-melfa/)

*These clips show separate project stages. The lab video documents physical motion. The numerical comparison below uses the saved simulation.*

**Basil Hussain · My contribution**

I worked on the Kinect capture setup, wrote Python routines to extract and convert motion data, and prepared the recordings for comparison with robot targets.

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

**Basil Wahid Hussain · Bhargav Ravindra Koshti · Shriraj Pramod Kasar · Vivek Prakash Gholap**

B.E. Robotics and Automation Engineering, K. K. Wagh Institute of Engineering Education & Research, Nashik, India · 2023–24

Prof. Dr. P. J. Pawar supervised the capstone. Vijay Deore at Gabriel India Limited provided industrial guidance. Dinaz Kazi contributed to the subsequent research and simulation analysis.
