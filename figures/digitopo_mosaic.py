"""Draws figures/digitopo-mosaic.png: four short digitopo examples, each
with its code and its result. The code shown is the code that is run.

    pip install digitopo matplotlib scikit-image
    python figures/digitopo_mosaic.py
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap
from skimage import data

GROUND = "#111827"  # colours of the digitopo logo
OBJECT = "#9FB1CC"
SKELETON = "#FF9A3D"
END = "#FFFFFF"
JUNCTION = "#E11D48"
CODE_BG = "#1F2937"
CODE_FG = "#E5E7EB"

# The inputs, as in the documentation of scikit-image.
horse = ~data.horse()  # True on the horse
blobs = data.binary_blobs(256, blob_size_fraction=0.08, volume_fraction=0.4, rng=3)
shapes = data.binary_blobs(256, blob_size_fraction=0.25, volume_fraction=0.5, rng=1)
coins = data.coins()

EXAMPLES = [
    (
        "Curvilinear skeleton and its points",
        """\
from digitopo import skeleton, topology

skel = skeleton.curvilinear_skeleton(horse, 8)
ends = topology.end_points(skel, 8)
junctions = topology.junction_points(skel, 8)""",
    ),
    (
        "Topology kept by the ultimate skeleton",
        """\
from digitopo import skeleton, topology

ult = skeleton.ultimate_skeleton(blobs, 8)
before = topology.topology(blobs, 8)
after = topology.topology(ult, 8)""",
    ),
    (
        "Euclidean distance map",
        """\
from digitopo import distance

d = np.sqrt(distance.distance_map(shapes))""",
    ),
    (
        "Watershed from labelled markers",
        """\
from digitopo import watershed
from skimage.filters import sobel

markers = np.zeros(coins.shape, np.int32)
markers[coins < 30] = 1    # background
markers[coins > 150] = 2   # coins
labels = watershed.watershed_labels(
    sobel(coins), markers, 8)""",
    ),
]


def run(code):
    """Runs one example and returns its variables."""
    names = {"np": np, "horse": horse, "blobs": blobs, "shapes": shapes, "coins": coins}
    exec(code, names)
    return names


def show_code(ax, title, code, note=None):
    ax.set_facecolor(CODE_BG)
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.text(0.04, 0.9, title, color=SKELETON, fontsize=10.5, fontweight="bold",
            family="DejaVu Sans", va="top", transform=ax.transAxes)
    ax.text(0.04, 0.72, code, color=CODE_FG, fontsize=8, family="DejaVu Sans Mono",
            va="top", linespacing=1.45, transform=ax.transAxes)
    if note:
        ax.text(0.04, 0.07, note, color=OBJECT, fontsize=8, family="DejaVu Sans Mono",
                va="bottom", linespacing=1.45, transform=ax.transAxes)


def show_image(ax, image, **kwargs):
    ax.imshow(image, interpolation="nearest", **kwargs)
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)


def tile(fig, cell, title, code, note=None):
    """A code box above an image; returns the axes of the image."""
    sub = cell.subgridspec(2, 1, height_ratios=[0.62, 1], hspace=0.04)
    show_code(fig.add_subplot(sub[0]), title, code, note)
    return fig.add_subplot(sub[1])


def main():
    fig = plt.figure(figsize=(9, 10.6), facecolor="white")
    grid = fig.add_gridspec(2, 2, hspace=0.06, wspace=0.04,
                            left=0.01, right=0.99, top=0.995, bottom=0.005)

    # 1. Skeleton of the horse, its end points (white), its junctions (red).
    title, code = EXAMPLES[0]
    v = run(code)
    picture = np.where(horse, 1, 0)
    picture[v["skel"]] = 2
    ax = tile(fig, grid[0, 0], title, code)
    show_image(ax, picture, cmap=ListedColormap([GROUND, OBJECT, SKELETON]), vmin=0, vmax=2)
    for points, colour in ((v["ends"], END), (v["junctions"], JUNCTION)):
        rows, cols = np.nonzero(points)
        ax.scatter(cols, rows, s=14, c=colour, edgecolors=GROUND, linewidths=0.5)

    # 2. Ultimate skeleton: a point per object, a loop per hole.
    title, code = EXAMPLES[1]
    v = run(code)
    before, after = v["before"], v["after"]
    note = (f"# before: objects={before.objects}, holes={before.holes}\n"
            f"# after:  objects={after.objects}, holes={after.holes}")
    ax = tile(fig, grid[0, 1], title, code, note)
    show_image(ax, blobs, cmap=ListedColormap([GROUND, OBJECT]))
    rows, cols = np.nonzero(v["ult"])
    ax.scatter(cols, rows, s=4, c=SKELETON, marker="s", linewidths=0)

    # 3. Distance map, in pixels.
    title, code = EXAMPLES[2]
    v = run(code)
    d = np.ma.masked_where(~shapes, v["d"])
    cmap = plt.get_cmap("magma").copy()
    cmap.set_bad(GROUND)
    show_image(tile(fig, grid[1, 0], title, code), d, cmap=cmap)

    # 4. Watershed of the coins: the lines between the two labels.
    title, code = EXAMPLES[3]
    v = run(code)
    ax = tile(fig, grid[1, 1], title, code)
    show_image(ax, coins, cmap="gray")
    lines = v["labels"] == 0
    show_image(ax, np.ma.masked_where(~lines, lines), cmap=ListedColormap([SKELETON]))

    out = Path(__file__).with_name("digitopo-mosaic.png")
    fig.savefig(out, dpi=200)
    print(out)


if __name__ == "__main__":
    main()
