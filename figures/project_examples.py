"""The pink26 and digitopo examples of projects.html: runs each example,
saves its result as figures/<project>-<name>.png, and writes the table of
the code (highlighted by Pygments) and the results into projects.html,
between the two "<project> examples" comments of each project. The code
shown is the code that is run.

    pip install digitopo matplotlib scikit-image pygments
    pip install <path of a clone of pink26>     # pink26 is not on PyPI
    python figures/project_examples.py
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


def draw_distance(v):
    d = np.ma.masked_where(~v["shapes"], v["d"])
    cmap = plt.get_cmap("magma").copy()
    cmap.set_bad(GROUND)
    fig, ax = new_axes(d.shape)
    ax.imshow(d, cmap=cmap, interpolation="nearest")
    return fig


def draw_topology(v):
    fig, ax = new_axes(v["blobs"].shape)
    ax.imshow(v["blobs"], cmap=ListedColormap([GROUND, OBJECT]), interpolation="nearest")
    rows, cols = np.nonzero(v["ult"])
    ax.scatter(cols, rows, s=14, c=SKELETON, marker="s", linewidths=0)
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


# project: [(name, title, code, drawing, comment added after the code, alt text)]
EXAMPLES = {
    "pink26": [
        (
            "skeleton",
            "Curvilinear skeleton, end points and junctions",
            """\
from pink26 import skeleton, topology

skel = skeleton.curvilinear_skeleton(horse, 8)
ends = topology.end_points(skel, 8)
junctions = topology.junction_points(skel, 8)""",
            draw_skeleton,
            None,
            "The curvilinear skeleton of a horse, in orange, with its end points in "
            "white and its junctions in red",
        ),
        (
            "distance",
            "Euclidean distance map",
            """\
from pink26 import distance

d = np.sqrt(distance.distance_map(shapes))""",
            draw_distance,
            None,
            "The Euclidean distance map of a few shapes, from dark at the border "
            "to light at the centre",
        ),
    ],
    "digitopo": [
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
            "Coins with, in orange, the watershed lines between the coins and the "
            "background",
        ),
    ],
}


def table(project, examples):
    """Runs the examples of a project; returns the HTML of their table."""
    formatter = HtmlFormatter(nowrap=True)
    figures = []
    for name, title, code, draw, note, alt in examples:
        variables = dict(INPUTS)
        exec(code, variables)
        shown = code + ("\n\n" + note(variables) if note else "")
        fig = draw(variables)
        image = f"figures/{project}-{name}.png"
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
    return (
        '            <div class="examples">\n'
        + "\n".join(figures)
        + "\n            </div>\n"
    )


def main():
    page = PAGE.read_text(encoding="utf-8")
    for project, examples in EXAMPLES.items():
        begin = f"<!-- {project} examples: begin (written by figures/project_examples.py) -->"
        end = f"<!-- {project} examples: end -->"
        start = page.index(begin) + len(begin)
        stop = page.index(end)
        page = page[:start] + "\n" + table(project, examples) + "            " + page[stop:]
        print(f"{project}: {len(examples)} examples")
    PAGE.write_text(page, encoding="utf-8")


if __name__ == "__main__":
    main()
