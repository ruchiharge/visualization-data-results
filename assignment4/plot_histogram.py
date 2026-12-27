import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt


parser = argparse.ArgumentParser(
    description="Plot degree and node-count columns from Pig histogram output."
)
parser.add_argument("input", type=Path, help="Local tab-separated histogram file")
parser.add_argument(
    "-o",
    "--output",
    type=Path,
    default=Path("subject-degree-histogram.png"),
    help="Output image path",
)
args = parser.parse_args()

with args.input.open(newline="", encoding="utf-8") as source:
    points = [(int(row[0]), int(row[1])) for row in csv.reader(source, delimiter="\t")]

if not points:
    raise SystemExit("The histogram file is empty.")
if any(degree <= 0 or count <= 0 for degree, count in points):
    raise SystemExit("Histogram values must be positive to use logarithmic axes.")

degrees, node_counts = zip(*points)
plt.scatter(degrees, node_counts, s=12)
plt.xscale("log")
plt.yscale("log")
plt.xlabel("Outgoing edges per subject")
plt.ylabel("Number of subjects")
plt.title("Subject out-degree distribution")
plt.tight_layout()
plt.savefig(args.output, dpi=160)
print(f"Saved {args.output}")
