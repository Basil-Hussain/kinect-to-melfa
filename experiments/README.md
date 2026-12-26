# Experimental work

These files document the alternatives explored during the capstone. Run the [current analysis](../mimic/) to reproduce the 96-target comparison. The original scripts use different input conventions and dependencies, and several are incomplete.

## From a fixed column index to named channels

The first Python tools moved along a row by either three or six columns at a time. This works only for particular skeletons. For example, the main Brekel recording stores translation and Z, X, Y rotations on each arm joint. The shoulder test stores only three rotation channels per arm joint. A single hard-coded index can silently read a position as an angle.

The [new reader](../mimic/bvh.py) uses the channel declarations on each joint. It reads the motion table without reconstructing a skeleton. This matters because the archived arm-only export ends its hierarchy early. Applications requiring a complete hierarchy should use the full capture.

| Original work | What to look for |
| --- | --- |
| [Angle parser](original/bvhtoang.py) and [RoboDK prototype](original/bvhtoang_robodk.py) | Frame traversal, formatting and an early API experiment. The live connection and invocation are disabled in this archive. |
| [Shoulder version 1](original/bvhtoang_axis.py) and [version 2](original/bvhtoang_1.py) | Two different per-frame approximations of a shoulder with fewer axes. Neither performs a continuity search. The first returns radians even though the old formatter says degrees. |
| [Matrix prototype](original/matcvt.py) | Z–Y–X rotation products. Its assumptions differ from the Z–X–Y channel order in the traced recording. |
| [Coordinates](original/coordinates.py), [formatting](original/coordinates_format.py) and [DXF trial](original/coordinates_dxf.py) | Experiments with channel indexing, scaling and output. DXF dimensions were never implemented. A scaled triplet alone cannot establish a world-space hand position. |
| [Plotting](original/plotang.py) | Preliminary relative-angle inspection. |

The scripts were copied from the team's Mimick conversions folder. Personal machine paths were replaced, examples were put behind main guards, and the file named “bvhtoang copy” was renamed “bvhtoang_axis”. Some experimental inputs, including the older new_soft recording and vendor DXFs, are absent. The historical scripts use combinations of bvh, NumPy, matplotlib, ezdxf and the RoboDK API. None of those packages are required by the current analysis.

## Additional motion studies

| Files | Scope |
| --- | --- |
| [front.bvh](motions/front.bvh) and [spray_painting.bvh](motions/spray_painting.bvh) | A separate 293-frame recording with 159 and 60 channels respectively. |
| [paint.bvh](motions/paint.bvh) and [j5.bvh](motions/j5.bvh) | Another capture and reduced example, each 424 frames. |
| [Robot_shoulder.bvh](motions/Robot_shoulder.bvh) | 590-frame input named in the shoulder scripts. |
| [Other motion files](motions/) | Early experiments. The archived final.bvh declares 24 channels but has extra values in its rows. The current reader rejects it. |
| [Shape trials](shapes/) | Circle, rectangle and triangle captures with separate numeric exports. The triangle has 304 motion rows and 273 CSV rows. Treat them as separate observations. |
| [Angle and coordinate exports](exports/) | Original intermediate results for waving, elbow, shoulder, and additional motion trials. |
| [Example stations](../stations/examples/) | Independent Mitsubishi wave, elbow and movement tests, a Yaskawa SIA20D sweep and a Siasun experiment. |

The booth recordings illustrate alternative workcells. The original booth files embed local assembly paths and industrial geometry, so only the simulation clips appear here. No experiment in this directory establishes physical tracking error or coating quality.
