"""The timing tables of the digitopo card of projects.html, from the JSON
files of figures/timings/ (one per machine, written by benches/timings.py
of the digitopo repository). Writes the tables between the two
"digitopo timings" comments of projects.html.

    python figures/project_timings.py

The first table gives the times of pink26 and digitopo on every machine
(in the order of the file names), the second the speed-up of digitopo.
"""

import html
import json
import re
from pathlib import Path

HERE = Path(__file__).parent
PAGE = HERE.parent / "projects.html"
BEGIN = "<!-- digitopo timings: begin (written by figures/project_timings.py) -->"
END = "<!-- digitopo timings: end -->"
INDENT = "            "


def seconds(t):
    if t < 0.01:
        return f"{t * 1000:.2f} ms"
    if t < 0.1:
        return f"{t * 1000:.1f} ms"
    if t < 1:
        return f"{t * 1000:.0f} ms"
    if t < 10:
        return f"{t:.2f} s"
    return f"{t:.1f} s"


def function_name(name):
    """distance_map (squared Euclidean): the name as code, the rest as text."""
    code, _, rest = name.partition(" (")
    return f"<code>{html.escape(code)}</code>" + (f" ({html.escape(rest)}" if rest else "")


def grouped(rows):
    """The indices of the rows, grouped by image, in the order of first appearance."""
    groups = {}
    for i, row in enumerate(rows):
        groups.setdefault(row["image"], []).append(i)
    return groups.items()


def ratio(pink26, digitopo):
    r = pink26 / digitopo
    text = f"×{r:.2g}" if r < 10 else f"×{r:.0f}"
    return f'<td class="ratio{" slower" if r < 1 else ""}">{text}</td>'


def machine_name(m):
    """Intel(R) Core(TM) i5-7500 CPU @ 3.40GHz -> Intel Core i5-7500."""
    cpu = re.sub(r"\((R|TM)\)", "", m["cpu"])
    cpu = re.sub(r"\s+CPU\s*@.*$", "", cpu)
    cpu = " ".join(cpu.split())
    return f"{cpu}, {m['cores']} cores, {m['os']}"


def machine_head(machines, span):
    return "".join(
        f'<th scope="colgroup" colspan="{span}" class="machine">{html.escape(m["machine"]["label"])}'
        f'<span>{html.escape(machine_name(m["machine"]))}</span></th>'
        for m in machines
    )


def times_table(machines):
    """pink26 and digitopo (all cores) on every machine."""
    rows = []
    for image, indices in grouped(machines[0]["rows"]):
        rows.append(f'<tr class="group"><th colspan="{2 * len(machines) + 1}" scope="rowgroup">'
                    f'{html.escape(image)}</th></tr>')
        for i in indices:
            cells = "".join(
                f'<td class="first">{seconds(m["rows"][i]["pink26"])}</td>'
                f'<td class="fast">{seconds(m["rows"][i]["digitopo"])}</td>'
                for m in machines
            )
            rows.append(f'<tr><th scope="row">{function_name(machines[0]["rows"][i]["function"])}</th>'
                        f'{cells}</tr>')
    sub = '<th scope="col" class="first">pink26</th><th scope="col">digitopo</th>' * len(machines)
    return (
        '<table class="timings">\n'
        '<caption>Times of pink26 (C) and digitopo (Rust, all cores), by machine</caption>\n'
        f'<thead><tr><th scope="col" rowspan="2">Function</th>{machine_head(machines, 2)}</tr>\n'
        f'<tr>{sub}</tr></thead>\n'
        '<tbody>\n' + "\n".join(rows) + "\n</tbody>\n</table>"
    )


def ratios_table(machines):
    """Speed-up of digitopo over pink26 on every machine."""
    rows = []
    for image, indices in grouped(machines[0]["rows"]):
        rows.append(f'<tr class="group"><th colspan="{len(machines) + 1}" scope="rowgroup">'
                    f'{html.escape(image)}</th></tr>')
        for i in indices:
            cells = "".join(ratio(m["rows"][i]["pink26"], m["rows"][i]["digitopo"]) for m in machines)
            rows.append(f'<tr><th scope="row">{function_name(machines[0]["rows"][i]["function"])}</th>'
                        f'{cells}</tr>')
    return (
        '<table class="timings">\n'
        '<caption>Speed-up of digitopo over pink26 (time of pink26 / time of digitopo)</caption>\n'
        f'<thead><tr><th scope="col">Function</th>{machine_head(machines, 1)}</tr></thead>\n'
        '<tbody>\n' + "\n".join(rows) + "\n</tbody>\n</table>"
    )


def main():
    files = sorted((HERE / "timings").glob("*.json"))
    machines = [json.loads(f.read_text(encoding="utf-8")) for f in files]
    for m in machines:
        assert all(row["same"] for row in m["rows"]), m["machine"]["label"]
        assert [(r["function"], r["image"]) for r in m["rows"]] == \
               [(r["function"], r["image"]) for r in machines[0]["rows"]], "different cases"
    tables = [times_table(machines), ratios_table(machines)]
    ref = machines[0]["machine"]
    pythons = " or ".join(sorted({".".join(m["machine"]["python"].split(".")[:2]) for m in machines}))
    note = (
        f'<p class="note">Best of 5 runs (3 above one second), pink26 {ref["pink26"]} and '
        f'digitopo {ref["digitopo"]} from their releases, Python {pythons}. '
        "Images of random blobs; the two libraries give the same result in every case, "
        "on every machine. digitopo runs on all the cores, but the cores matter only for "
        "<code>simple_points</code> and <code>distance_map</code>: the other speed-ups come "
        "from the algorithms, and are nearly the same on one thread. "
        'Script: <a href="https://github.com/alainlebret/digitopo/blob/main/benches/timings.py">'
        "benches/timings.py</a>.</p>"
    )
    block = (
        '<div class="timings-block">\n<h4>Computation times</h4>\n'
        + "\n".join(f'<div class="table-scroll">\n{t}\n</div>' for t in tables)
        + "\n" + note + "\n</div>"
    )
    block = "\n".join(INDENT + line for line in block.split("\n"))
    page = PAGE.read_text(encoding="utf-8")
    start = page.index(BEGIN) + len(BEGIN)
    stop = page.index(END)
    page = page[:start] + "\n" + block + "\n" + INDENT + page[stop:]
    PAGE.write_text(page, encoding="utf-8")
    print(f"{len(machines)} machine(s): " + ", ".join(m["machine"]["label"] for m in machines))


if __name__ == "__main__":
    main()
