# Input data

| Repository file | Original name | Contents |
| --- | --- | --- |
| [capture.bvh](capture.bvh) | BrekelKinect_capture06_03_2024_12_12_31.bvh | Primary recording, 303 frames × 108 channels |
| [arm.bvh](arm.bvh) | test.bvh | Reduced export, 303 frames × 30 channels |
| [angles_spray_j3.txt](angles/angles_spray_j3.txt) | angles_spray_j3.txt | Upper-arm Z, X, Y followed by forearm Y and hand Y |
| [angles_spray_noj3.txt](angles/angles_spray_noj3.txt) | angles_spray_noj3.txt | Upper-arm X, Y followed by forearm Y and hand Y |

Frames are one-based. Angles are in degrees. The angle text exports use different joint labels. The first file's “Joint 4” is the forearm value that maps to robot J3. The file names refer to the number of upper-arm angles retained during experimentation.

Both exports contain damaged headings. The analysis matches each group of three joint lines against the full recording. The reduced file is also preserved as recorded, including the incomplete hierarchy before MOTION. Use capture.bvh for skeleton tools that need a balanced hierarchy.

## Try another recording

The converter reads one frame per line and resolves RightArm, RightForeArm and RightHand channels by name. It expects the same coordinate convention as the capture. To keep every third frame starting at frame 21, run the following from the repository root.

```bash
python -m mimic.convert data/capture.bvh --start 21 --stride 3 > sweep.csv
```

That selects 95 samples. The 96-target analysis also includes the initial pose at frame 1. The derived CSV contains frame, capture time in seconds and six angles. These are values for review in joint space. No timing law, robot limits or motion controller is applied.
