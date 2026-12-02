"""The digitopo examples of projects.html: runs each example, saves its
result as figures/digitopo-<name>.png, and writes the table of the code
(highlighted by Pygments) and the results into projects.html, between the
two "digitopo examples" comments. The code shown is the code that is run.

    pip install digitopo matplotlib scikit-image pygments
    python figures/digitopo_examples.py
"""

import html
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import ListedColormap  # noqa: E402
from pygments import highlight  # noqa: E402
from pygments.formatters import HtmlFormatter  # noqa: E402
from pygments.lexers import PythonLexer  # noqa: E402
from skimage import data  # noqa: E402

HERE = Path(__file__).parent
PAGE = HERE.parent / "projects.html"
BEGIN = "<!-- digitopo examples: begin (written by figures/digitopo_examples.py) -->"
END = "<!-- digitopo examples: end -->"

GROUND = "#111827"  # colours of the digitopo logo
OBJECT = "#9FB1CC"
SKELETON = "#FF9A3D"
END_POINT = "#FFFFFF"
JUNCTION = "#E11D48"
SCALE = 2  # each pixel of an image is drawn as SCALE x SCALE pixels

# The inputs, from scikit-image.
INPUTS = {
    "np": np,
    "horse": ~data.horse(),  # True on the horse
    "blobs": data.binary_blobs(256, blob_size_fraction=0.08, volume_fraction=0.4, rng=3),
    "shapes": data.binary_blobs(256, blob_size_fraction=0.25, volume_fraction=0.5, rng=1),
    "coins": data.coins(),
}


def new_axes(shape):
    """A figure of the size of the image (times SCALE), with no margin."""
    rows, cols = shape
    fig = plt.figure(figsize=(cols * SCALE / 100, rows * SCALE / 100), dpi=100)
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_axis_off()
    return fig, ax


def draw_skeleton(v):
    picture = np.where(v["horse"], 1, 0)
    picture[v["skel"]] = 2
    fig, ax = new_axes(picture.shape)
    ax.imshow(picture, cmap=ListedColormap([GROUND, OBJECT, SKELETON]), vmin=0, vmax=2,
              interpolation="nearest")
    for points, colour in ((v["ends"], END_POINT), (v["junctions"], JUNCTION)):
        rows, cols = np.nonzero(points)
        ax.scatter(cols, rows, s=30, c=colour, edgecolors=GROUND, linewidths=0.8)
    return fig


def draw_topology(v):
    fig, ax = new_axes(v["blobs"].shape)
    ax.imshow(v["blobs"], cmap=ListedColormap([GROUND, OBJECT]), interpolation="nearest")
    rows, cols = np.nonzero(v["ult"])
    ax.scatter(cols, rows, s=14, c=SKELETON, marker="s", linewidths=0)
    return fig


def draw_distance(v):
    d = np.ma.masked_where(~v["shapes"], v["d"])
    cmap = plt.get_cmap("magma").copy()
    cmap.set_bad(GROUND)
    fig, ax = new_axes(d.shape)
    ax.imshow(d, cmap=cmap, interpolation="nearest")
    return fig


def draw_watershed(v):
    lines = v["labels"] == 0
    fig, ax = new_axes(lines.shape)
    ax.imshow(v["coins"], cmap="gray", interpolation="nearest")
    ax.imshow(np.ma.masked_where(~lines, lines), cmap=ListedColormap([SKELETON]),
              interpolation="nearest")
    return fig


def topology_note(v):
    b, a = v["before"], v["after"]
    return (f"# before: objects={b.objects}, holes={b.holes}, euler={b.euler}\n"
            f"# after:  objects={a.objects}, holes={a.holes}, euler={a.euler}")


# name, title, code, drawing, comment added after the code (or None), alt text
EXAMPLES = [
    (
        "skeleton",
        "Curvilinear skeleton, end points and junctions",
        """\
from digitopo import skeleton, topology

skel = skeleton.curvilinear_skeleton(horse, 8)
ends = topology.end_points(skel, 8)
junctions = topology.junction_points(skel, 8)""",
        draw_skeleton,
        None,
        "The curvilinear skeleton of a horse, in orange, with its end points in white "
        "and its junctions in red",
    ),
    (
        "topology",
        "The ultimate skeleton keeps the topology",
        """\
from digitopo import skeleton, topology

ult = skeleton.ultimate_skeleton(blobs, 8)
before = topology.topology(blobs, 8)
after = topology.topology(ult, 8)""",
        draw_topology,
        topology_note,
        "Blobs and their ultimate skeleton: one orange point per object, "
        "and a closed curve around the only hole",
    ),
    (
        "distance",
        "Euclidean distance map",
        """\
from digitopo import distance

d = np.sqrt(distance.distance_map(shapes))""",
        draw_distance,
        None,
        "The Euclidean distance map of a few shapes, from dark at the border "
        "to light at the centre",
    ),
    (
        "watershed",
        "Watershed from labelled markers",
        """\
from digitopo import watershed
from skimage.filters import sobel

markers = np.zeros(coins.shape, np.int32)
markers[coins < 30] = 1    # background
markers[coins > 150] = 2   # coins
labels = watershed.watershed_labels(
    sobel(coins), markers, 8)""",
        draw_watershed,
        None,
        "Coins with, in orange, the watershed lines between the coins and the background",
    ),
]


def main():
    formatter = HtmlFormatter(nowrap=True)
    figures = []
    for name, title, code, draw, note, alt in EXAMPLES:
        variables = dict(INPUTS)
        exec(code, variables)
        shown = code + ("\n\n" + note(variables) if note else "")
        fig = draw(variables)
        image = f"figures/digitopo-{name}.png"
        fig.savefig(HERE.parent / image, dpi=100, facecolor=GROUND)
        width, height = (int(x) for x in fig.get_size_inches() * 100)
        plt.close(fig)
        figures.append(
            f'                <figure class="example">\n'
            f"                    <figcaption>{html.escape(title)}</figcaption>\n"
            f'                    <pre class="code"><code>'
            f"{highlight(shown, PythonLexer(), formatter).rstrip()}</code></pre>\n"
            f'                    <img src="{image}" alt="{html.escape(alt)}" '
            f'width="{width}" height="{height}" loading="lazy" />\n'
            f"                </figure>"
        )

    block = (
        f"{BEGIN}\n"
        f'            <div class="examples">\n'
        + "\n".join(figures)
        + "\n            </div>\n"
        '            <p class="note">The inputs <code>horse</code>, <code>blobs</code>, '
        "<code>shapes</code> and <code>coins</code> come from "
        "<code>skimage.data</code>; each image is the result of the code beside it.</p>\n"
        f"            {END}"
    )
    page = PAGE.read_text(encoding="utf-8")
    start = page.index(BEGIN)
    end = page.index(END) + len(END)
    PAGE.write_text(page[:start] + block + page[end:], encoding="utf-8")
    print(f"{PAGE}: {len(figures)} examples")


if __name__ == "__main__":
    main()
