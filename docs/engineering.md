# Engineering notes

[Project overview](../README.md) · [All 96 targets](../results/targets.csv) · [Three differences](../results/differences.csv)

## The problem

A spray operator can demonstrate a sweep in a few seconds. Teaching an industrial robot the same motion involves defining a sequence of poses, working around the robot's joint limits and checking the path in the cell. We explored how much of that initial programming work a markerless demonstration could supply.

Our starting point was the manual painting of shock absorbers at Gabriel India Limited in Nashik. The team built a laboratory proof of concept and modelled two workcell concepts. The laboratory exercise used a Mitsubishi MELFA RV-8CRL without dispensing paint.

## The capture and processing pipeline

The project explored Kinect for Xbox 360, a Visual Studio capture application, Brekel Kinect, Blender and BVHacker. The reproducible example starts from a Brekel Biovision Hierarchy (BVH) file. The original capture application survives in the backup as compiled binaries. The repository starts at the portable capture file so it works without a depth camera or Kinect drivers.

| Stage | Project file | What the check establishes |
| --- | --- | --- |
| Capture | [capture.bvh](../data/capture.bvh) | 303 motion rows, 108 channels and a declared frame interval of 0.0333333 seconds |
| Reduction | [arm.bvh](../data/arm.bvh) | 303 rows and 30 channels. The five selected rotation channels agree with the full capture within 0.00001° |
| Angle export | [Three upper-arm angles](../data/angles/angles_spray_j3.txt) and [two upper-arm angles](../data/angles/angles_spray_noj3.txt) | 303 groups of values per file. Each export has 255 intact frame labels |
| Simulation | [RV-8CRL station](../stations/rv8crl.rdk) | 96 stored vectors of six joint angles, read independently of the capture |
| Laboratory | [Motion clip](media/lab.mp4) | A physical robot moves in the lab. The controller log needed to link that run to a particular station save is unavailable |

### Why the labels matter

There are 48 damaged or missing frame headings in each text export. A reader that looks only for intact headings will count 255 frames and lose the end of the sweep. The [comparison](../mimic/analysis.py) groups the surviving joint lines in order, checks their layout and compares every numeric group with the corresponding BVH row to within 0.001°. It also verifies the positions of the surviving labels. This recovers the alignment without editing the files.

### Reconstructing the station

The full recording stores positions followed by Z, X and Y rotations. Each selected angle is a joint-local value, in degrees. The channel names are read from the hierarchy to avoid assuming that every skeleton uses the same column order.

| Station axis | Source | Values within 0.01° |
| --- | --- | ---: |
| J1 | RightArm · Xrotation | 96 / 96 |
| J2 | RightArm · Yrotation | 95 / 96 |
| J3 | RightForeArm · Yrotation | 96 / 96 |
| J4 | Fixed at zero | 96 / 96 |
| J5 | RightHand · Yrotation | 94 / 96 |
| J6 | Fixed at zero | 96 / 96 |

The [station reader](../mimic/station.py) checks the file's SHA-256 digest and uncompressed length. It finds each numbered target record in this specific save and reads six little-endian floating-point values. It reads no angles from the BVH or text exports. A changed station is rejected because the binary layout may differ.

The reconstruction assumes one-based capture frames **1, 21, 24, 27, …, 303**. That gives 96 targets, with a longer initial interval. Each selected frame produces the six values above. The first mapping uses 43.4504°, −2.43367°, 23.8791°, 0°, 0.202821° and 0°. The saved target is approximately 43.45°, −2.43°, 23.87°, 0°, 0.20° and 0°.

A match means an absolute numerical difference of at most 0.01° between two files. The tolerance reflects the precision of the stored targets. Capture time is calculated as (frame − 1) × frame interval. Robot execution time cannot be inferred from it.

## What a review caught

| Target | Frame | Axis | Mapped angle | Stored angle | Stored minus mapped |
| ---: | ---: | --- | ---: | ---: | ---: |
| 34 | 117 | J5 | 23.4298° | 22.43° | −0.9998° |
| 45 | 150 | J2 | 111.209° | 11.20° | −100.009° |
| 61 | 198 | J5 | 7.24368° | 72.00° | +64.75632° |

The two targets on either side of target 45 store 108.93° and 109.79° for J2. Inserting 11.20° between them introduces an abrupt reversal in the sequence. This is why checking individual joint values matters even when the overall sweep looks plausible. All three exceptions remain in the original file. Their cause is unknown.

Among the four moving axes, 381 of 384 values agree within tolerance. At 93 of the 96 targets, every axis agrees. These counts describe correspondence between files. A physical tracking test would require synchronized commanded and measured trajectories.

## Joint limits and rate checks

Target 45 illustrates why two checks are useful. Frame 150 maps to **111.209°** on J2, above the standard upper limit of 110°. The stored target is **11.20°**, inside the range. Moving from 108.93° at target 44 to 11.20° about 0.1 seconds later would require an average rate of about **977°/s** on the capture timeline. The rate check catches the jump even though both stored angles are in range.

The [checker](../mimic/checks.py) uses the standard RV-8CRL specifications from [Mitsubishi Electric's MELFA CR series catalogue, PDF page 12](https://dl.mitsubishielectric.com/dl/fa/document/catalog/robot/l-09123eng/l09123a.pdf#page=12).

| Axis | Allowed angle (inclusive) | Published peak speed |
| --- | ---: | ---: |
| J1 | −170° to 170° | 288°/s |
| J2 | −110° to 110° | 321°/s |
| J3 | 0° to 165° | 360°/s |
| J4 | −200° to 200° | 337°/s |
| J5 | −120° to 120° | 450°/s |
| J6 | −360° to 360° | 720°/s |

For each consecutive pair of output rows, the checker divides the absolute joint angle change by the elapsed capture time. It preserves full turns and accounts for gaps in frame numbers. With `--stride`, skipped frames are outside the check. Use the default stride of 1 to inspect every frame. A positive `--max-deg-s` sets a second ceiling for all axes. The lower ceiling applies on each axis.

| Input to [the converter](../README.md#check-a-motion-for-joint-limits-and-jumps) | Findings at default limits |
| --- | --- |
| `data/capture.bvh --check` | J2 exceeds 110° at frames 148–152. J5 reaches 472.4°/s from frame 163 to 164. |
| `--station --check` | J2 jumps at 44 → 45 → 46 (977.3 and 985.9°/s). J5 jumps at 60 → 61 → 62 (630.1 and 671.8°/s). |

These are estimates based on the recording. Robot execution times are unknown. Mounting can restrict J1, and the achievable speeds depend on posture, travel and load. The check leaves each angle unchanged and does not evaluate collisions, singularities, acceleration or controller limits. A clean result cannot establish safe operation.

## Other approaches the team explored

The upper arm has three rotational degrees of freedom. The team investigated representing shoulder motion with two angles while preserving the approximate direction of the upper arm. Another design objective was to limit changes between successive solutions. The [archived prototypes](../experiments/) contain frame-by-frame approximations. The station examined here supports direct channel selection and subsampling. The comparison therefore makes no claim that a shoulder optimizer generated the 96 vectors.

The project also tested hand-coordinate exports for simple shapes. Reconstructing a tool path would require a consistent skeleton hierarchy, a verified transformation to the robot base, tool calibration and orientation constraints. The original coordinate trials do not establish that transformation.

| Articulated booth | Cartesian gantry |
| --- | --- |
| [![Robot approaching hanging parts](media/booth.jpg)](media/booth.mp4) | [![Gantry facing a row of parts](media/gantry.jpg)](media/gantry.mp4) |
| The articulated arm changes approach angle through wrist motion. | The gantry uses linear travel to position the spray head. |

These are engineering concepts. The project did not measure coating thickness, transfer efficiency or production throughput.

## Laboratory workflow and scope

The team used MELFA BASIC VI and MELSOFT RT ToolBox3 in the college lab. The capstone report describes a virtual controller workspace, point storage, joint-interpolated movements and a return to a safe pose. The example in the report contains an override setting, but it cannot identify the speed of any particular recorded run. The physical test supports a qualitative demonstration of motion only.

For a follow-up experiment, instrument a fresh, supervised paint-free trial. Record the controller program version, calibrated tool and base frames, target identifiers, commanded and measured positions, and timestamps. Comparing those signals would support a physical tracking metric. Process testing would separately require controlled spray distance, traverse speed, material flow and measured film thickness.

## Source record

The original project report was *Development of Robotic System for Spray Painting Operation using Mimicking Technology*, K. K. Wagh Institute of Engineering Education & Research, 2023–24. The capture workflow appears in chapter 3, the shoulder design on printed pages 40–43, and the controller and demonstration on pages 49–51. The technical notes here summarize that work without reproducing signed documents or student records.

The lab clip is a silent crop from 12 to 48 seconds of the original lab recording. The skeleton video illustrates the separate 293-frame example. The booth and gantry clips are excerpts from separate RoboDK simulations. The preview places them side by side for comparison of project stages. They have independent timelines.

### Side-by-side motion recordings

The [motion viewer](https://basil-hussain.github.io/kinect-to-melfa/#comparisons) puts the human demonstration on the left. The Hello and Shoulder clips preserve the original split-screen edits, including all frames at 60 fps and the RoboDK view on the right. The web copies use H.264 and omit audio.

The [spray-painting comparison](https://basil-hussain.github.io/kinect-to-melfa/#spray) pairs the 10.4-second gesture from `SPRAYPAINTING KINECT.mp4` with a crop of the paint-free lab recording from 13.0 to 23.4 seconds. This side-by-side edit uses separate trials at their original playback speeds. The recordings share no time reference and cannot establish physical tracking accuracy.
