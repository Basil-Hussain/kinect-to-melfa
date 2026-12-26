"""Render the J2 review window for the README using the exported CSV."""

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
with (ROOT / "results/targets.csv").open(encoding="utf-8") as stream:
    window = [r for r in csv.DictReader(stream) if 40 <= int(r["target"]) <= 50]


def xy(record, column):
    return (68 + 52 * (int(record["target"]) - 40), 235 - 1.5 * float(record[column]))


def path(column):
    return " ".join("%.3f,%.3f" % xy(r, column) for r in window)


def label(x, y, content, size=14, color="#bdcdd9", weight=400, anchor="start"):
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
        f'font-weight="{weight}" text-anchor="{anchor}">{content}</text>'
    )


mint = "#97f4c4"
amber = "#ffc480"
elements = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="920" height="292" viewBox="0 0 920 292">',
    "<title>At target 45, stored J2 drops sharply below the mapped angle.</title>",
    '<rect width="920" height="292" rx="10" fill="#102132"/>',
    '<g font-family="Arial, sans-serif">',
    label(25, 31, "J2   /   ARM ROTATION", 15, "#ffffff", 700),
    label(355, 31, "●   Mapped BVH", 15, mint),
    label(489, 31, "◆   Station", 15, amber),
]
for degrees in range(0, 121, 30):
    y = 235 - degrees * 1.5
    elements.append(f'<path d="M68 {y}H588" stroke="#31475b"/>')
    elements.append(label(54, y + 5, f"{degrees}°", anchor="end"))
for r in window:
    x, y = xy(r, "rdk_j2")
    elements.append(label(x, 263, r["target"], 15, anchor="middle"))
elements.extend(
    [
        f'<polyline points="{path("bvh_j2")}" fill="none" stroke="{mint}" stroke-width="4"/>',
        f'<polyline points="{path("rdk_j2")}" fill="none" stroke="{amber}" '
        'stroke-width="3" stroke-dasharray="5 5"/>',
    ]
)
for r in window:
    x, y = xy(r, "rdk_j2")
    elements.append(f'<path d="M{x} {y - 5}l5 5 -5 5 -5 -5Z" fill="{amber}"/>')
mid = window[5]
x, y = xy(mid, "bvh_j2")
delta = float(mid["rdk_j2"]) - float(mid["bvh_j2"])
elements.extend(
    [
        f'<circle cx="{x}" cy="{y}" r="6" fill="{mint}"/>',
        '<path d="M622 32V260" stroke="#3c5165"/>',
        label(652, 60, "TARGET 45   /   FRAME " + mid["bvh_frame"], 15, "#ffffff", 700),
        label(652, 112, f"{float(mid['bvh_j2']):.3f}°", 30, mint, 700),
        label(652, 136, "Mapped from RightArm Y", 16),
        label(652, 182, f"{float(mid['rdk_j2']):.2f}°", 30, amber, 700),
        label(652, 206, "Stored in RoboDK", 16),
        label(652, 251, f"Difference  {delta:+.3f}°", 17, "#ffffff", 700),
        "</g></svg>",
    ]
)
(ROOT / "results/target-45.svg").write_text(
    "\n".join(elements) + "\n", encoding="utf-8"
)
